package com.foss.aihub.utils

import android.content.Context
import android.os.Build
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

object CrashLogger {
    private const val FILE_NAME = "aihub_crash.log"

    fun install(context: Context) {
        val previous = logFile(context)
        if (previous.exists() && previous.length() > 0L) {
            context.getSharedPreferences("crash_diagnostic", Context.MODE_PRIVATE)
                .edit().putBoolean("previous_crash", true).apply()
        }
        val old = Thread.getDefaultUncaughtExceptionHandler()
        Thread.setDefaultUncaughtExceptionHandler { thread, throwable ->
            try {
                append(context, "UNCAUGHT_EXCEPTION thread=${thread.name}\n${throwable.stackTraceToString()}")
            } catch (_: Throwable) {
            }
            old?.uncaughtException(thread, throwable)
        }
    }

    fun hasPreviousCrash(context: Context): Boolean =
        context.getSharedPreferences("crash_diagnostic", Context.MODE_PRIVATE)
            .getBoolean("previous_crash", false)

    fun clearPreviousCrash(context: Context) {
        context.getSharedPreferences("crash_diagnostic", Context.MODE_PRIVATE)
            .edit().putBoolean("previous_crash", false).apply()
    }

    fun log(context: Context, title: String, detail: String = "") {
        append(context, "$title\n$detail")
    }

    fun logFile(context: Context): File {
        val dir = context.getExternalFilesDir("crash_logs") ?: File(context.filesDir, "crash_logs")
        if (!dir.exists()) dir.mkdirs()
        return File(dir, FILE_NAME)
    }

    private fun append(context: Context, text: String) {
        val stamp = SimpleDateFormat("yyyy-MM-dd HH:mm:ss.SSS", Locale.US).format(Date())
        val device = "Android ${Build.VERSION.RELEASE} (SDK ${Build.VERSION.SDK_INT}), ${Build.MANUFACTURER} ${Build.MODEL}"
        logFile(context).appendText("\n[$stamp] $device\n$text\n")
    }
}
