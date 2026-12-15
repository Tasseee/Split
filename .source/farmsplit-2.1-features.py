from pathlib import Path
import os
import re

root = Path(os.environ.get("FARMSPLIT_ROOT", ".")).resolve()
java = root / "src/main/java/de/farmsplit"

def require_file(path: Path) -> str:
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")

# A backup is a copy of the complete JSON file, which stores both statistics and settings.
data_path = java / "FarmData.java"
data = require_file(data_path)
backup_methods = r'''    /** Creates a timestamped backup of every FarmSplit setting and statistic. */
    public static synchronized java.nio.file.Path createBackup() throws java.io.IOException {
        FarmData current = get();
        current.save();
        if (!java.nio.file.Files.exists(FILE)) {
            throw new java.io.IOException("FarmSplit-Konfiguration wurde nicht gespeichert.");
        }
        java.nio.file.Path directory = FILE.getParent().resolve("farmsplit-backups");
        java.nio.file.Files.createDirectories(directory);
        java.nio.file.Path target = directory.resolve("farmsplit-backup-" + System.currentTimeMillis() + ".json");
        java.nio.file.Files.copy(FILE, target, java.nio.file.StandardCopyOption.REPLACE_EXISTING);

        java.util.List<java.nio.file.Path> backups;
        try (java.util.stream.Stream<java.nio.file.Path> stream = java.nio.file.Files.list(directory)) {
            backups = stream.filter(p -> p.getFileName().toString().startsWith("farmsplit-backup-")
                            && p.getFileName().toString().endsWith(".json"))
                    .sorted(java.util.Comparator.comparingLong(p -> p.toFile().lastModified()))
                    .toList();
        }
        for (int i = 0; i < backups.size() - 25; i++) {
            java.nio.file.Files.deleteIfExists(backups.get(i));
        }
        return target;
    }

    /** Number of regular timestamped backups currently available. */
    public static synchronized int backupCount() {
        java.nio.file.Path directory = FILE.getParent().resolve("farmsplit-backups");
        if (!java.nio.file.Files.isDirectory(directory)) return 0;
        try (java.util.stream.Stream<java.nio.file.Path> stream = java.nio.file.Files.list(directory)) {
            return (int) stream.filter(p -> p.getFileName().toString().startsWith("farmsplit-backup-")
                    && p.getFileName().toString().endsWith(".json")).count();
        } catch (java.io.IOException ignored) {
            return 0;
        }
    }

    /** Restores the newest valid backup after first preserving the current file. */
    public static synchronized boolean restoreLatestBackup() throws java.io.IOException {
        java.nio.file.Path directory = FILE.getParent().resolve("farmsplit-backups");
        if (!java.nio.file.Files.isDirectory(directory)) return false;
        java.nio.file.Path latest;
        try (java.util.stream.Stream<java.nio.file.Path> stream = java.nio.file.Files.list(directory)) {
            latest = stream.filter(p -> p.getFileName().toString().startsWith("farmsplit-backup-")
                            && p.getFileName().toString().endsWith(".json"))
                    .max(java.util.Comparator.comparingLong(p -> p.toFile().lastModified()))
                    .orElse(null);
        }
        if (latest == null) return false;

        String json = java.nio.file.Files.readString(latest);
        FarmData checked;
        try {
            checked = GSON.fromJson(json, FarmData.class);
        } catch (RuntimeException ex) {
            throw new java.io.IOException("Das Backup ist beschädigt und konnte nicht gelesen werden.", ex);
        }
        if (checked == null || checked.recipients == null || checked.sales == null || checked.payouts == null
                || !Double.isFinite(checked.unpaid) || !Double.isFinite(checked.lifetimeEarned)
                || checked.unpaid < 0 || checked.lifetimeEarned < 0) {
            throw new java.io.IOException("Das Backup enthält ungültige FarmSplit-Daten.");
        }

        FarmData current = get();
        current.save();
        if (java.nio.file.Files.exists(FILE)) {
            java.nio.file.Path safety = directory.resolve("farmsplit-pre-restore-" + System.currentTimeMillis() + ".json");
            java.nio.file.Files.copy(FILE, safety, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
        }
        java.nio.file.Files.copy(latest, FILE, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
        instance = null;
        load();
        return true;
    }

'''
if "public static synchronized java.nio.file.Path createBackup()" not in data:
    marker = "    public synchronized void save() {"
    if marker not in data:
        raise SystemExit("FarmData save() marker not found; no backup methods applied")
    data = data.replace(marker, backup_methods + marker, 1)
data_path.write_text(data, encoding="utf-8")

# Add a full Control Center navigation button to the existing main menu.
screen_path = java / "FarmScreen.java"
screen = require_file(screen_path)
if "FarmSplit Control Center" not in screen:
    screen, count = re.subn(r"(private static final int H\s*=\s*)\d+(;)", r"\g<1>426\2", screen, count=1)
    if count != 1:
        raise SystemExit("Could not expand FarmScreen height for Control Center button")
    screen, count = re.subn(r"y\s*\+\s*381", "y + 409", screen, count=1)
    if count != 1:
        raise SystemExit("Could not relocate FarmScreen footer below the Control Center button")
    marker = "    @Override\n    public void renderBackground(DrawContext ctx,"
    index = screen.find(marker)
    if index < 0:
        raise SystemExit("FarmScreen renderBackground marker not found")
    close = screen.rfind("    }\n", 0, index)
    if close < 0:
        raise SystemExit("Could not locate end of FarmScreen init()")
    button = '''        addDrawableChild(ButtonWidget.builder(Text.literal("FarmSplit Control Center"), b ->
                mc.setScreen(new FarmControlScreen()))
                .dimensions(x + 16, y + 376, W - 32, 20).build());

'''
    screen = screen[:close] + button + screen[close:]
screen_path.write_text(screen, encoding="utf-8")

control_source = Path(".source/FarmControlScreen.java")
if not control_source.is_file():
    raise SystemExit(".source/FarmControlScreen.java is missing")
(java / "FarmControlScreen.java").write_text(control_source.read_text(encoding="utf-8"), encoding="utf-8")
print("FarmSplit 2.1 features applied successfully")
