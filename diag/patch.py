from pathlib import Path

main = Path("app/src/main/java/com/foss/aihub/MainActivity.kt")
s = main.read_text()
if "import com.foss.aihub.utils.CrashLogger" not in s:
    s = s.replace("import com.foss.aihub.utils.CloudDataHandler\n", "import com.foss.aihub.utils.CloudDataHandler\nimport com.foss.aihub.utils.CrashLogger\n")
needle = "        settingsManager = SettingsManager(this)\n"
insert = '''        CrashLogger.install(this)
        if (CrashLogger.hasPreviousCrash(this)) {
            Toast.makeText(this, "检测到上次异常退出，日志已保存到 Android/data/${packageName}/files/crash_logs/aihub_crash.log", Toast.LENGTH_LONG).show()
            CrashLogger.clearPreviousCrash(this)
        }
'''
if needle not in s:
    raise SystemExit("MainActivity install anchor missing")
s = s.replace(needle, insert + needle, 1)
old_catch = '''                            } catch (_: Exception) {
                                onboardingComplete = false
                                settingsManager.setOnboardingCompleted(false)
                            }'''
new_catch = '''                            } catch (e: Exception) {
                                CrashLogger.log(this@MainActivity, "DATA_LOAD_FAILED", e.stackTraceToString())
                                onboardingComplete = false
                                settingsManager.setOnboardingCompleted(false)
                            }'''
if old_catch not in s:
    raise SystemExit("MainActivity catch anchor missing")
s = s.replace(old_catch, new_catch, 1)
old_load = "    private suspend fun loadAllData(): Pair<List<AiService>, HashSet<String>> {"
new_destroy = '''    override fun onDestroy() {
        CrashLogger.log(this, "ACTIVITY_DESTROYED", "isChangingConfigurations=$isChangingConfigurations")
        if (!isChangingConfigurations) CrashLogger.markCleanExit(this)
        super.onDestroy()
    }

'''
if old_load not in s:
    raise SystemExit("MainActivity loadAllData anchor missing")
s = s.replace(old_load, new_destroy + old_load, 1)
main.write_text(s)

client = Path("app/src/main/java/com/foss/aihub/ui/webview/WebViewClient.kt")
s = client.read_text()
if "import android.webkit.RenderProcessGoneDetail" not in s:
    s = s.replace("import android.webkit.WebViewClient\n", "import android.webkit.WebViewClient\nimport android.webkit.RenderProcessGoneDetail\n")
if "import com.foss.aihub.utils.CrashLogger" not in s:
    s = s.replace("import com.foss.aihub.utils.readAssetsFile\n", "import com.foss.aihub.utils.CrashLogger\nimport com.foss.aihub.utils.readAssetsFile\n")
needle = "    override fun onPageStarted(view: WebView?, url: String?, favicon: Bitmap?) {"
insert = '''    override fun onRenderProcessGone(view: WebView?, detail: RenderProcessGoneDetail): Boolean {
        CrashLogger.log(context, "WEBVIEW_RENDERER_GONE", "service=" + service.name + " didCrash=" + detail.didCrash() + " priorityAtExit=" + detail.rendererPriorityAtExit())
        CrashLogger.markRendererCrash(context, detail.didCrash())
        context.runOnUiThread {
            android.widget.Toast.makeText(context, "网页进程异常，已记录诊断日志，请重新打开页面", android.widget.Toast.LENGTH_LONG).show()
        }
        return true
    }

'''
if needle not in s:
    raise SystemExit("WebViewClient anchor missing")
s = s.replace(needle, insert + needle, 1)
client.write_text(s)
print("DIAGNOSTIC_PATCH_OK")
