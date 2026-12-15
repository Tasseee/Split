package de.farmsplit;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;

import java.io.IOException;

public class FarmControlScreen extends Screen {
    private static final int W = 460;
    private static final int H = 360;
    private static final int GOLD = 0xFFE8A93A;
    private static final int GREEN = 0xFF5FE08A;
    private static final int WHITE = 0xFFFFFFFF;
    private static final int MUTED = 0xFF9AA3B5;
    private static final int PANEL = 0xFF141821;
    private static final int CARD = 0xFF1E2431;
    private static final int BORDER = 0xFF343C50;

    public FarmControlScreen() {
        super(Text.literal("FarmSplit Control Center"));
    }

    private int left() { return (width - W) / 2; }
    private int top() { return (height - H) / 2; }

    @Override
    protected void init() {
        int x = left();
        int y = top();
        MinecraftClient mc = MinecraftClient.getInstance();

        addDrawableChild(ButtonWidget.builder(Text.literal("Auszahlungshistorie"), b ->
                mc.setScreen(new FarmHistoryScreen()))
                .dimensions(x + 16, y + 260, 206, 20).build());
        addDrawableChild(ButtonWidget.builder(Text.literal("Einstellungen & HUD"), b ->
                mc.setScreen(new FarmSettingsScreen()))
                .dimensions(x + 228, y + 260, 216, 20).build());
        addDrawableChild(ButtonWidget.builder(Text.literal("Backup erstellen"), b -> {
            try {
                java.nio.file.Path backup = FarmData.createBackup();
                if (mc.player != null) mc.player.sendMessage(Text.literal(
                        "FarmSplit-Backup erstellt: " + backup.getFileName()).formatted(Formatting.GREEN), false);
            } catch (IOException ex) {
                if (mc.player != null) mc.player.sendMessage(Text.literal(
                        "Backup fehlgeschlagen: " + ex.getMessage()).formatted(Formatting.RED), false);
            }
        }).dimensions(x + 16, y + 288, 206, 20).build());
        addDrawableChild(ButtonWidget.builder(Text.literal("Letztes Backup laden"), b -> {
            try {
                if (FarmData.restoreLatestBackup()) {
                    if (mc.player != null) mc.player.sendMessage(Text.literal(
                            "FarmSplit-Backup wiederhergestellt. Vorheriger Stand wurde zusätzlich gesichert.")
                            .formatted(Formatting.GREEN), false);
                    mc.setScreen(new FarmControlScreen());
                } else if (mc.player != null) {
                    mc.player.sendMessage(Text.literal("Noch kein FarmSplit-Backup vorhanden.")
                            .formatted(Formatting.YELLOW), false);
                }
            } catch (IOException ex) {
                if (mc.player != null) mc.player.sendMessage(Text.literal(
                        "Wiederherstellen fehlgeschlagen: " + ex.getMessage()).formatted(Formatting.RED), false);
            }
        }).dimensions(x + 228, y + 288, 216, 20).build());
        addDrawableChild(ButtonWidget.builder(Text.literal("Zurück zum FarmSplit-Menü"), b ->
                mc.setScreen(new FarmScreen()))
                .dimensions(x + 16, y + 316, W - 32, 20).build());
    }

    private double forecastRate(FarmData d) {
        double rolling = Math.max(0, d.rollingPerHour());
        double active = Math.max(0, d.avgPerActiveHour());
        if (rolling > 0 && active > 0) return rolling * 0.60 + active * 0.40;
        return Math.max(rolling, active);
    }

    private String etaText(FarmData d, double rate) {
        if (d.goal <= 0) return "Kein Einnahmeziel gesetzt";
        double remaining = Math.max(0, d.goal - d.unpaid);
        if (remaining <= 0) return "Ziel erreicht";
        if (rate <= 0) return "Noch keine verlässliche Prognose";
        long minutes = Math.max(1, (long) Math.ceil((remaining / rate) * 60.0));
        if (minutes >= 1440) return "Noch ca. " + (minutes / 1440) + " Tage, " + ((minutes % 1440) / 60) + " Std.";
        if (minutes >= 60) return "Noch ca. " + (minutes / 60) + " Std., " + (minutes % 60) + " Min.";
        return "Noch ca. " + minutes + " Minuten";
    }

    private void card(DrawContext ctx, int x, int y, int w, String label, String value, int accent) {
        ctx.fill(x, y, x + w, y + 44, CARD);
        border(ctx, x, y, w, 44, BORDER);
        ctx.fill(x, y, x + 2, y + 44, accent);
        ctx.drawText(textRenderer, label, x + 8, y + 7, MUTED, false);
        ctx.drawText(textRenderer, value, x + 8, y + 23, accent, true);
    }

    private void border(DrawContext ctx, int x, int y, int w, int h, int color) {
        ctx.fill(x, y, x + w, y + 1, color);
        ctx.fill(x, y + h - 1, x + w, y + h, color);
        ctx.fill(x, y, x + 1, y + h, color);
        ctx.fill(x + w - 1, y, x + w, y + h, color);
    }

    @Override
    public void renderBackground(DrawContext ctx, int mouseX, int mouseY, float delta) {
        super.renderBackground(ctx, mouseX, mouseY, delta);
        FarmData d = FarmData.get();
        int x = left();
        int y = top();
        double rate = forecastRate(d);

        ctx.fill(x - 2, y - 2, x + W + 2, y + H + 2, GOLD);
        ctx.fill(x, y, x + W, y + H, PANEL);
        ctx.fill(x, y, x + W, y + 27, 0xFF1B2130);
        ctx.fill(x, y + 27, x + W, y + 28, GOLD);
        ctx.drawText(textRenderer, Text.literal("FARMSPLIT CONTROL CENTER").formatted(Formatting.GOLD, Formatting.BOLD),
                x + 12, y + 9, WHITE, true);
        String level = "LEVEL " + d.level();
        ctx.drawText(textRenderer, level, x + W - 14 - textRenderer.getWidth(level), y + 9, MUTED, false);

        int cw = 138;
        int c1 = x + 16;
        int c2 = c1 + cw + 6;
        int c3 = c2 + cw + 6;
        card(ctx, c1, y + 36, cw, "HEUTE", FarmData.money(d.todayEarned()), GREEN);
        card(ctx, c2, y + 36, cw, "GESAMT VERDIENT", FarmData.money(d.lifetimeEarned), WHITE);
        card(ctx, c3, y + 36, cw, "OFFEN", FarmData.money(d.unpaid), GOLD);

        ctx.drawText(textRenderer, "GEWINN-PROGNOSE · bei gleichbleibender Farmrate", x + 16, y + 89, MUTED, false);
        card(ctx, c1, y + 103, cw, "NÄCHSTE 1 STD.", FarmData.money(rate), WHITE);
        card(ctx, c2, y + 103, cw, "NÄCHSTE 4 STD.", FarmData.money(rate * 4), WHITE);
        card(ctx, c3, y + 103, cw, "NÄCHSTE 8 STD.", FarmData.money(rate * 8), WHITE);

        String goalText = d.goal > 0
                ? "ZIEL " + FarmData.money(d.unpaid) + " / " + FarmData.money(d.goal) + " · " + etaText(d, rate)
                : "EINNAHMEZIEL · nicht aktiviert";
        ctx.drawText(textRenderer, goalText, x + 16, y + 160, d.goal > 0 ? GOLD : MUTED, false);
        int barX = x + 16;
        int barW = W - 32;
        ctx.fill(barX, y + 174, barX + barW, y + 182, CARD);
        double goalProgress = d.goal > 0 ? Math.max(0, Math.min(1, d.unpaid / d.goal)) : 0;
        ctx.fill(barX, y + 174, barX + (int) (barW * goalProgress), y + 182, GOLD);

        int progressPct = (int) Math.round(Math.max(0, Math.min(1, d.levelProgress())) * 100);
        ctx.drawText(textRenderer, "LEVEL-FORTSCHRITT " + progressPct + "% · " + d.lifetimeSales + " Verkäufe gesamt",
                x + 16, y + 191, MUTED, false);
        ctx.fill(barX, y + 205, barX + barW, y + 212, CARD);
        ctx.fill(barX, y + 205, barX + (int) (barW * progressPct / 100.0), y + 212, GREEN);

        String bestDay = "Bester Tag: " + FarmData.money(d.bestDayEarned)
                + (d.bestDayDate == null || d.bestDayDate.isBlank() ? "" : " (" + d.bestDayDate + ")");
        String bestSale = "Größter Verkauf: " + FarmData.money(d.bestSale) + " · Heute: " + d.todaySales + " Verkäufe";
        ctx.drawText(textRenderer, bestDay, x + 16, y + 222, MUTED, false);
        ctx.drawText(textRenderer, bestSale, x + 16, y + 236, MUTED, false);

        String rateInfo = rate > 0 ? "Prognose basiert auf 60-Minuten-Rate und aktiver Stundenrate."
                : "Für eine Prognose werden zuerst weitere Verkäufe benötigt.";
        String backupInfo = "Backups: " + FarmData.backupCount() + " · gespeichert in .minecraft/config/farmsplit-backups";
        ctx.drawText(textRenderer, backupInfo, x + 16, y + 248, GREEN, false);
        ctx.drawText(textRenderer, rateInfo, x + 16, y + 338, MUTED, false);
    }
}
