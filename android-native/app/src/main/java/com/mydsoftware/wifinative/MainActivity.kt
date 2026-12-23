package com.mydsoftware.wifinative

import android.Manifest
import android.app.Activity
import android.content.ContentValues
import android.content.pm.PackageManager
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.net.wifi.WifiInfo
import android.os.Build
import android.os.Bundle
import android.provider.MediaStore
import android.view.Gravity
import android.view.ViewGroup
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import org.json.JSONObject
import java.time.Instant

class MainActivity : Activity() {
    private lateinit var status: TextView
    private val requestCode = 7301

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(32, 48, 32, 32)
        }
        val title = TextView(this).apply {
            text = "MYD WiFi Native Bridge"
            textSize = 22f
        }
        status = TextView(this).apply {
            text = "برای دریافت نوع امنیت اتصال فعلی، مجوزهای لازم را بدهید و دکمه را بزنید."
            textSize = 16f
            setPadding(0, 28, 0, 28)
        }
        val button = Button(this).apply {
            text = "خواندن و ذخیره اطلاعات اتصال"
            setOnClickListener { readAndExport() }
        }
        root.addView(title)
        root.addView(status, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
        ))
        root.addView(button)
        setContentView(root)
    }

    private fun requiredPermissions(): Array<String> {
        val permissions = mutableListOf(Manifest.permission.ACCESS_FINE_LOCATION)
        if (Build.VERSION.SDK_INT >= 33) permissions.add(Manifest.permission.NEARBY_WIFI_DEVICES)
        return permissions.toTypedArray()
    }

    private fun readAndExport() {
        val missing = requiredPermissions().filter {
            checkSelfPermission(it) != PackageManager.PERMISSION_GRANTED
        }
        if (missing.isNotEmpty()) {
            requestPermissions(missing.toTypedArray(), requestCode)
            return
        }
        try {
            val cm = getSystemService(ConnectivityManager::class.java)
            val network = cm.activeNetwork
            val caps = network?.let { cm.getNetworkCapabilities(it) }
            if (caps == null || !caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI)) {
                status.text = "اتصال Wi-Fi فعالی پیدا نشد."
                return
            }
            val wifi = caps.transportInfo as? WifiInfo
            if (wifi == null) {
                status.text = "Android اطلاعات WifiInfo را ارائه نکرد."
                return
            }
            val type = wifi.currentSecurityType
            val typeName = securityTypeName(type)
            val bssid = wifi.bssid?.takeIf {
                it.isNotBlank() && it != "02:00:00:00:00:00"
            }
            if (bssid == null) {
                status.text = "BSSID در دسترس نیست؛ برای جلوگیری از اتصال داده اشتباه، خروجی صادر نشد."
                return
            }
            val payload = JSONObject().apply {
                put("schema_version", 1)
                put("provider", "android-native")
                put("captured_at", Instant.now().toString())
                put("android_sdk", Build.VERSION.SDK_INT)
                put("ssid", wifi.ssid?.removeSurrounding("\""))
                put("bssid", bssid.lowercase())
                put("frequency_mhz", wifi.frequency)
                put("link_speed_mbps", wifi.linkSpeed)
                put("security_type_id", type)
                put("security_type", typeName)
                put("security_source", "WifiInfo.getCurrentSecurityType")
            }
            exportJson(payload)
            status.text = "اطلاعات ذخیره شد. نوع امنیت مذاکره‌شده: $typeName\nBSSID: $bssid\nمسیر: Download/MYD-WiFi/current-connection.json"
            Toast.makeText(this, "گزارش Native Bridge ذخیره شد", Toast.LENGTH_LONG).show()
        } catch (e: SecurityException) {
            status.text = "مجوز دسترسی کافی نیست: ${e.message}"
        } catch (e: Exception) {
            status.text = "خطا در خواندن اتصال: ${e.message}"
        }
    }

    private fun securityTypeName(type: Int): String = when (type) {
        WifiInfo.SECURITY_TYPE_OPEN -> "OPEN"
        WifiInfo.SECURITY_TYPE_WEP -> "WEP"
        WifiInfo.SECURITY_TYPE_PSK -> "PSK"
        WifiInfo.SECURITY_TYPE_EAP -> "EAP"
        WifiInfo.SECURITY_TYPE_SAE -> "SAE"
        WifiInfo.SECURITY_TYPE_OWE -> "OWE"
        WifiInfo.SECURITY_TYPE_WAPI_PSK -> "WAPI_PSK"
        WifiInfo.SECURITY_TYPE_WAPI_CERT -> "WAPI_CERT"
        WifiInfo.SECURITY_TYPE_EAP_WPA3_ENTERPRISE -> "EAP_WPA3_ENTERPRISE"
        WifiInfo.SECURITY_TYPE_EAP_WPA3_ENTERPRISE_192_BIT -> "EAP_WPA3_ENTERPRISE_192_BIT"
        WifiInfo.SECURITY_TYPE_PASSPOINT_R1_R2 -> "PASSPOINT_R1_R2"
        WifiInfo.SECURITY_TYPE_PASSPOINT_R3 -> "PASSPOINT_R3"
        WifiInfo.SECURITY_TYPE_DPP -> "DPP"
        else -> "UNKNOWN"
    }

    private fun exportJson(payload: JSONObject) {
        val resolver = contentResolver
        val collection = MediaStore.Downloads.EXTERNAL_CONTENT_URI
        resolver.delete(
            collection,
            "${MediaStore.MediaColumns.DISPLAY_NAME}=? AND ${MediaStore.MediaColumns.RELATIVE_PATH}=?",
            arrayOf("current-connection.json", "Download/MYD-WiFi/")
        )
        val values = ContentValues().apply {
            put(MediaStore.MediaColumns.DISPLAY_NAME, "current-connection.json")
            put(MediaStore.MediaColumns.MIME_TYPE, "application/json")
            put(MediaStore.MediaColumns.RELATIVE_PATH, "Download/MYD-WiFi/")
        }
        val uri = resolver.insert(collection, values)
            ?: throw IllegalStateException("ساخت فایل خروجی در Downloads ناموفق بود")
        resolver.openOutputStream(uri)?.bufferedWriter(Charsets.UTF_8)?.use {
            it.write(payload.toString(2))
            it.newLine()
        } ?: throw IllegalStateException("نوشتن فایل خروجی ناموفق بود")
    }

    override fun onRequestPermissionsResult(
        requestCode: Int, permissions: Array<out String>, grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == this.requestCode && grantResults.isNotEmpty() &&
            grantResults.all { it == PackageManager.PERMISSION_GRANTED }) {
            readAndExport()
        } else if (requestCode == this.requestCode) {
            status.text = "مجوزها داده نشدند؛ دریافت BSSID و اتصال دقیق ممکن نیست."
        }
    }
}
