from pathlib import Path
import os

root = Path(os.environ["FARMSPLIT_ROOT"])
base = root / "src/main/java/de/farmsplit"
client_path = base / "FarmSplitClient.java"
data_path = base / "FarmData.java"
screen_path = base / "FarmScreen.java"

def once(src, old, new, label):
    n = src.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected 1 marker, found {n}")
    return src.replace(old, new, 1)

# Add a user-configurable literal phrase for server-specific payment confirmations.
data = data_path.read_text(encoding="utf-8")
field = '    public String messageRegex = "\\\\+\\\\$([\\\\d.,]+)\\\\s*\\\\(Basis";\n'
data = once(data, field, field +
    '    /** Optional extra text fragment from the server successful /pay response. */\n'
    '    public String paymentSuccessText = "";\n', "FarmData payment field")
load_marker = '        if (instance.messageRegex == null || instance.messageRegex.isBlank())\n'
pos = data.find(load_marker)
if pos < 0:
    raise SystemExit("FarmData load marker missing")
end = data.find("\n", data.find("instance.messageRegex = ", pos))
if end < 0:
    raise SystemExit("FarmData default line missing")
data = data[:end + 1] + '        if (instance.paymentSuccessText == null) instance.paymentSuccessText = "";\n' + data[end + 1:]
data_path.write_text(data, encoding="utf-8")

client = client_path.read_text(encoding="utf-8")
client = once(client, '        String regex = d.messageRegex;\n',
    '        // Check a pending /pay transaction before parsing ordinary farm sales.\n'
    '        if (handlePendingPayoutMessage(text, d)) return;\n\n'
    '        String regex = d.messageRegex;\n', "onMessage insertion")

handler = r'''    /**
     * Only server/system messages are inspected. A payout is recorded automatically
     * only when a success phrase, the exact recipient and the exact amount all match.
     */
    private static boolean handlePendingPayoutMessage(String text, FarmData d) {
        if (text == null || text.isBlank() || !d.hasPendingPayout()) return false;
        String lower = text.toLowerCase(Locale.ROOT);
        boolean recipientMatches = containsWholeName(text, d.pendingRecipient);
        boolean amountMatches = containsAmount(text, d.pendingAmount);

        // A rejection must win over any success-like text in the same message.
        boolean failure = containsAny(lower,
                "nicht genug geld", "nicht genügend geld", "zu wenig geld", "fehlgeschlagen",
                "abgelehnt", "konnte nicht", "nicht möglich", "not enough", "insufficient",
                "failed", "denied", "could not", "cannot pay", "payment was rejected",
                "player not found", "unknown player", "nicht online");
        if (failure && (recipientMatches || containsAny(lower, "zahlung", "pay", "geld", "money", "payment"))) {
            if (d.cancelPendingPayout()) {
                MinecraftClient mc = MinecraftClient.getInstance();
                if (mc.player != null) {
                    mc.player.sendMessage(prefix().append(Text.literal(
                            "Server hat die Zahlung abgelehnt. Dein Zähler bleibt unverändert.")
                            .formatted(Formatting.RED)), false);
                }
            }
            return true;
        }

        // Optional server-specific text configured with /farmsplit paymenttext.
        String customText = d.paymentSuccessText == null ? "" : d.paymentSuccessText.trim();
        boolean customSuccess = !customText.isEmpty()
                && lower.contains(customText.toLowerCase(Locale.ROOT));
        boolean standardSuccess = containsAny(lower,
                "gezahlt", "bezahlt", "überwiesen", "ueberwiesen", "gesendet", "transferiert",
                "zahlung erfolgreich", "erfolgreich bezahlt", "erfolgreich überwiesen",
                "you paid", "paid to", "successfully paid", "payment successful",
                "payment sent", "sent to", "you sent", "transferred to", "has been sent",
                "successfully sent", "received from", "hat erhalten");

        if ((customSuccess || standardSuccess) && recipientMatches && amountMatches) {
            completeDetectedPayout(d);
            return true;
        }
        return false;
    }

    private static void completeDetectedPayout(FarmData d) {
        String recipient = d.pendingRecipient;
        long amount = d.pendingAmount;
        if (!d.confirmPendingPayout()) return;
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc.player != null) {
            mc.player.sendMessage(prefix().append(Text.literal(
                    "Zahlung automatisch vom Server bestätigt: " + FarmData.money(amount) + " an "
                            + recipient + ". Der Zähler wurde aktualisiert.")
                    .formatted(Formatting.GREEN)), false);
        }
    }

    private static boolean containsAny(String text, String... fragments) {
        for (String fragment : fragments) if (text.contains(fragment)) return true;
        return false;
    }

    private static boolean containsWholeName(String text, String name) {
        if (name == null || name.isBlank()) return false;
        Pattern namePattern = Pattern.compile("(?i)(?<![A-Za-z0-9_])"
                + Pattern.quote(name) + "(?![A-Za-z0-9_])");
        return namePattern.matcher(text).find();
    }

    /** Supports common amount formats such as $12.528, $12,528 or 12528. */
    private static boolean containsAmount(String text, long expected) {
        Pattern amountPattern = Pattern.compile("(?<![A-Za-z0-9_])(?:[$€]\\\\s*)?([0-9][0-9.,]*)(?:\\\\s*[$€])?(?![A-Za-z0-9_])");
        Matcher matcher = amountPattern.matcher(text);
        while (matcher.find()) {
            String digits = matcher.group(1).replaceAll("[^0-9]", "");
            try {
                if (!digits.isEmpty() && Long.parseLong(digits) == expected) return true;
            } catch (NumberFormatException ignored) {
                // Ignore numeric fragments outside the long range.
            }
        }
        return false;
    }

'''
client = once(client, '    /** "12.528" -> 12528, "12.528,50" -> 12528.5 */\n',
    handler + '    /** "12.528" -> 12528, "12.528,50" -> 12528.5 */\n', "payment handler insertion")

command = '''                    .then(literal("paymenttext")
                            .then(literal("clear").executes(c -> {
                                FarmData d = FarmData.get();
                                d.paymentSuccessText = "";
                                d.save();
                                feedback(c.getSource(), "Eigener Zahlungs-Erkennungstext entfernt. Standarderkennung bleibt aktiv.");
                                return 1;
                            }))
                            .then(argument("text", StringArgumentType.greedyString()).executes(c -> {
                                String value = StringArgumentType.getString(c, "text").trim();
                                if (value.isBlank() || value.length() > 200) {
                                    feedback(c.getSource(), "Der Erkennungstext muss 1 bis 200 Zeichen lang sein.");
                                    return 0;
                                }
                                FarmData d = FarmData.get();
                                d.paymentSuccessText = value;
                                d.save();
                                feedback(c.getSource(), "Eigener Zahlungs-Erkennungstext gespeichert. Empfänger und Betrag werden weiterhin abgeglichen.");
                                return 1;
                            })))
                    .then(literal("key")
'''
client = once(client, '                    .then(literal("key")\n', command, "paymenttext command")
client = client.replace(
    '                            + d.pendingRecipient + ". Nach Server-Erfolg /farmsplit confirm, sonst /farmsplit cancel.")',
    '                            + d.pendingRecipient + ". Ich warte auf die Server-Rückmeldung.")')
client = client.replace(
    '                    "Zahlungsbefehl für " + FarmData.money(amount) + " an " + to + " gesendet. Der Zähler bleibt "\n'
    '                            + "bis zur Bestätigung erhalten. Bei erfolgreicher Serverzahlung: /farmsplit confirm; "\n'
    '                            + "bei Ablehnung: /farmsplit cancel.")',
    '                    "Zahlungsbefehl für " + FarmData.money(amount) + " an " + to + " gesendet. "\n'
    '                            + "Ich prüfe jetzt automatisch die Server-Rückmeldung; bis dahin bleibt dein Zähler sicher.")')
client_path.write_text(client, encoding="utf-8")

screen = screen_path.read_text(encoding="utf-8")
screen = once(screen,
    '                ? "OFFEN: " + FarmData.money(d.pendingAmount) + " an " + d.pendingRecipient + " – nach Server-Erfolg bestätigen"\n',
    '                ? "PRÜFE ZAHLUNG: " + FarmData.money(d.pendingAmount) + " an " + d.pendingRecipient + " – warte auf Server"\n',
    "FarmScreen status")
screen_path.write_text(screen, encoding="utf-8")
print("Automatic payment detection patch applied.")
