import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


class ViaLauncherBrandingTests(unittest.TestCase):
    def test_manifest_uses_via_branding_and_preserves_native_entrypoint(self):
        manifest = ET.parse(ROOT / "packaging/android/AndroidManifest.xml").getroot()
        app = manifest.find("application")
        self.assertEqual(app.get(ANDROID_NS + "label"), "Via-Launcher")
        self.assertEqual(app.get(ANDROID_NS + "icon"), "@drawable/via_launcher_icon")
        self.assertTrue((ROOT / "packaging/android/res/drawable/via_launcher_icon.xml").is_file())
        activity = app.find("activity")
        self.assertEqual(activity.get(ANDROID_NS + "theme"), "@style/ViaLauncherGameTheme")
        metadata = {item.get(ANDROID_NS + "name"): item.get(ANDROID_NS + "value")
                    for item in activity.findall("meta-data")}
        self.assertEqual(metadata.get("android.app.lib_name"), "horizon_android")
        self.assertEqual(metadata.get("android.app.func_name"), "horizon_on_create")

    def test_theme_and_installed_package_identity_are_preserved(self):
        styles = ET.parse(ROOT / "packaging/android/res/values/styles.xml").getroot()
        self.assertIsNotNone(styles.find("style[@name='ViaLauncherGameTheme']"))
        gradle = (ROOT / "packaging/android/build.gradle").read_text()
        self.assertIn("getOrElse('com.goydevv.horizon')", gradle)
        self.assertIn("namespace 'dev.horizon.android'", gradle)

    def test_dashboard_keeps_minecraft_263_and_no_old_visible_labels(self):
        source = (ROOT / "packaging/android/compose/HorizonComposeLauncher.kt").read_text()
        self.assertIn("Minecraft 26.3", source)
        self.assertIn('text = "VIA-LAUNCHER"', source)
        self.assertNotIn("GoyControl", source)
        self.assertNotIn("Horizon Android will soon be archived", source)
        self.assertNotIn("MOVING TO DIAMOND LAUNCHER", source)

    def test_dev_build_metadata_matches_workflow(self):
        workflow = (ROOT / ".github/workflows/android-dev.yml").read_text()
        metadata = (ROOT / "packaging/android/dev-builds.yml").read_text()
        self.assertEqual(workflow, metadata)
        self.assertIn("com.goydevv.horizon.dev", workflow)


if __name__ == "__main__":
    unittest.main()
