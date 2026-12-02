package com.deploydulupulangnanti.xbwatchfaces.companion

import android.content.ActivityNotFoundException
import android.content.Intent
import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private const val FacePackage = "com.deploydulupulangnanti.xbwatchfaces"
private const val PrivacyUrl = "https://seandyadryan.github.io/watch-faces-xb/"
private val Background = Color(0xFF101210)
private val Panel = Color(0xFF191D19)
private val Line = Color(0xFF353E35)
private val Light = Color(0xFFF1F4EE)
private val Muted = Color(0xFFB0BAAF)
private val Green = Color(0xFFBBF56B)

private enum class Palette(val title: String, val color: Color) {
    VOLT("Volt", Green),
    ICE("Ice", Color(0xFF86D9F7)),
    EMBER("Ember", Color(0xFFFF9E70)),
    MONO("Mono", Color(0xFFE7EBE6)),
}

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            var message by rememberSaveable { mutableStateOf("") }
            MaterialTheme(colorScheme = darkColorScheme(
                primary = Green,
                onPrimary = Color(0xFF182708),
                background = Background,
                onBackground = Light,
                surface = Panel,
                onSurface = Light,
                onSurfaceVariant = Muted,
                outline = Line,
            )) {
                Studio(
                    onStore = {
                        if (!open("market://details?id=$FacePackage")) {
                            if (!open("https://play.google.com/store/apps/details?id=$FacePackage")) {
                                message = "A Play Store or web browser is needed to open the listing."
                            }
                        }
                    },
                    onPrivacy = {
                        if (!open(PrivacyUrl)) message = "A web browser is needed to open the privacy policy."
                    },
                    onSupport = {
                        if (!open("mailto:seandyadryan2@gmail.com")) {
                            message = "Contact us at seandyadryan2@gmail.com."
                        }
                    },
                )
                if (message.isNotEmpty()) {
                    AlertDialog(
                        onDismissRequest = { message = "" },
                        text = { Text(message) },
                        confirmButton = { TextButton(onClick = { message = "" }) { Text("OK") } },
                    )
                }
            }
        }
    }

    private fun open(address: String): Boolean {
        val uri = Uri.parse(address)
        val action = if (uri.scheme == "mailto") Intent.ACTION_SENDTO else Intent.ACTION_VIEW
        return try {
            startActivity(Intent(action, uri))
            true
        } catch (_: ActivityNotFoundException) {
            false
        }
    }
}

@Composable
private fun Studio(onStore: () -> Unit, onPrivacy: () -> Unit, onSupport: () -> Unit) {
    var paletteIndex by rememberSaveable { mutableStateOf(0) }
    var ambient by rememberSaveable { mutableStateOf(false) }
    var tab by rememberSaveable { mutableStateOf(0) }
    val palette = Palette.entries[paletteIndex]

    Surface(color = Background, modifier = Modifier.fillMaxSize()) {
        BoxWithConstraints(Modifier.fillMaxSize().safeDrawingPadding()) {
            val split = maxWidth >= 680.dp
            Column(Modifier.widthIn(max = 1220.dp).fillMaxSize().align(Alignment.TopCenter)) {
                Header(tab, { tab = it }, Modifier.padding(horizontal = if (split) 32.dp else 20.dp))
                HorizontalDivider(color = Line)
                val scroll = rememberScrollState()
                Column(
                    Modifier.weight(1f).fillMaxWidth().verticalScroll(scroll)
                        .padding(horizontal = if (split) 32.dp else 20.dp, vertical = 18.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp),
                ) {
                    if (split) {
                        Row(horizontalArrangement = Arrangement.spacedBy(22.dp), modifier = Modifier.fillMaxWidth()) {
                            Box(Modifier.weight(1.16f)) { FaceStage(palette, ambient, split, { ambient = it }) }
                            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(16.dp)) {
                                if (tab == 0) {
                                    Controls(palette, { paletteIndex = it.ordinal }, onStore)
                                } else {
                                    Setup(onStore, onPrivacy, onSupport)
                                }
                            }
                        }
                    } else if (tab == 0) {
                        FaceStage(palette, ambient, split, { ambient = it })
                        Controls(palette, { paletteIndex = it.ordinal }, onStore)
                    } else {
                        Setup(onStore, onPrivacy, onSupport)
                    }
                }
            }
        }
    }
}

@Composable
private fun Header(tab: Int, select: (Int) -> Unit, modifier: Modifier = Modifier) {
    Row(
        modifier.fillMaxWidth().heightIn(min = 64.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.SpaceBetween,
    ) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(9.dp)) {
            Box(Modifier.size(36.dp).background(Green, RoundedCornerShape(9.dp)), contentAlignment = Alignment.Center) {
                Text("XB", color = Color(0xFF141D0F), fontWeight = FontWeight.Black, fontSize = 15.sp)
            }
            Text("Watch Faces", color = Light, fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
        }
        Row(Modifier.selectableGroup()) {
            listOf("Face", "Setup").forEachIndexed { index, label ->
                val selected = index == tab
                Box(
                    Modifier.heightIn(min = 48.dp).selectable(selected, role = Role.Tab, onClick = { select(index) })
                        .padding(horizontal = 10.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(label, color = if (selected) Green else Muted, fontWeight = FontWeight.SemiBold, fontSize = 13.sp)
                }
            }
        }
    }
}

@Composable
private fun FaceStage(palette: Palette, ambient: Boolean, expanded: Boolean, setAmbient: (Boolean) -> Unit) {
    Column(
        Modifier.fillMaxWidth().background(Panel, RoundedCornerShape(20.dp))
            .border(1.dp, Line, RoundedCornerShape(20.dp))
            .padding(horizontal = 16.dp, vertical = 15.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
            Column(Modifier.weight(1f)) {
                Text("Digital dial", fontSize = 12.sp, color = Muted)
                Text("XB", fontSize = 36.sp, fontWeight = FontWeight.Black, color = Light, lineHeight = 39.sp)
            }
            Text(palette.title, color = palette.color, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
        }
        Spacer(Modifier.height(7.dp))
        FacePreview(palette, ambient, Modifier.widthIn(max = if (expanded) 300.dp else 240.dp).fillMaxWidth(.93f).aspectRatio(1f))
        Spacer(Modifier.height(9.dp))
        Row(
            Modifier.fillMaxWidth().heightIn(min = 50.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(1f)) {
                Text("Always-on preview", color = Light, fontWeight = FontWeight.SemiBold, fontSize = 14.sp)
                Text("See the simplified display", color = Muted, fontSize = 11.sp)
            }
            Switch(checked = ambient, onCheckedChange = setAmbient,
                modifier = Modifier.semantics { contentDescription = "Always-on preview" })
        }
    }
}

@Composable
private fun Controls(palette: Palette, select: (Palette) -> Unit, onStore: () -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(11.dp)) {
        Text("Accent color", fontWeight = FontWeight.Bold, fontSize = 19.sp)
        Row(Modifier.fillMaxWidth().selectableGroup(), horizontalArrangement = Arrangement.spacedBy(7.dp)) {
            Palette.entries.forEach { option ->
                val selected = palette == option
                val shape = RoundedCornerShape(9.dp)
                Column(
                    Modifier.weight(1f).heightIn(min = 56.dp).background(Panel, shape)
                        .border(1.dp, if (selected) option.color else Line, shape)
                        .selectable(selected, role = Role.RadioButton, onClick = { select(option) })
                        .padding(vertical = 8.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(4.dp, Alignment.CenterVertically),
                ) {
                    Box(Modifier.size(13.dp).background(option.color, CircleShape))
                    Text(option.title, fontSize = 12.sp, fontWeight = FontWeight.Medium)
                }
            }
        }
        Button(
            onClick = onStore,
            modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp),
            shape = RoundedCornerShape(10.dp),
        ) { Text("Open watch face on Google Play", fontWeight = FontWeight.Bold) }
        Text("Preview only. Apply your chosen color on the watch.", color = Muted, fontSize = 12.sp)
    }
}

@Composable
private fun Setup(onStore: () -> Unit, onPrivacy: () -> Unit, onSupport: () -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("Set up your watch", fontWeight = FontWeight.Black, fontSize = 27.sp)
        Text("For Galaxy Watch7 and compatible watches running Wear OS 4 or later.", color = Muted, fontSize = 14.sp)
        Step("1", "Install the face", "Open Google Play and select your paired watch as the install device.")
        Step("2", "Add it to your watch", "Touch and hold your current face, then swipe to Add watch face and select XB Watch Faces.")
        Step("3", "Make it yours", "Touch and hold XB Watch Faces and tap Customize. Pick a color and choose what each complication shows.")
        Button(onClick = onStore, modifier = Modifier.fillMaxWidth().heightIn(min = 50.dp),
            shape = RoundedCornerShape(10.dp)) { Text("Open Google Play", fontWeight = FontWeight.Bold) }
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            TextButton(onClick = onPrivacy) { Text("Privacy policy") }
            TextButton(onClick = onSupport) { Text("Email support") }
        }
    }
}

@Composable
private fun Step(number: String, title: String, body: String) {
    Row(
        Modifier.fillMaxWidth().background(Panel, RoundedCornerShape(12.dp))
            .border(1.dp, Line, RoundedCornerShape(12.dp)).padding(13.dp),
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Box(Modifier.size(32.dp).background(Color(0xFF2B3924), RoundedCornerShape(6.dp)), contentAlignment = Alignment.Center) {
            Text(number, color = Green, fontSize = 15.sp, fontWeight = FontWeight.Bold)
        }
        Column(Modifier.weight(1f)) {
            Text(title, fontSize = 15.sp, fontWeight = FontWeight.Bold)
            Text(body, color = Muted, fontSize = 13.sp, lineHeight = 18.sp)
        }
    }
}

@Composable
private fun FacePreview(palette: Palette, ambient: Boolean, modifier: Modifier = Modifier) {
    val measure = rememberTextMeasurer()
    val label = if (ambient) "Always-on sample, 10:08" else
        "${palette.title} sample, 10:08, Wednesday 2, battery 72 percent, 8462 steps"
    Canvas(modifier.semantics { contentDescription = label }) {
        val factor = size.minDimension / 490f
        val margin = 20f * factor
        fun point(x: Float, y: Float) = Offset(margin + x * factor, margin + y * factor)
        fun block(x: Float, y: Float, w: Float, h: Float, color: Color, radius: Float = 0f) {
            drawRoundRect(color, point(x, y), Size(w * factor, h * factor), CornerRadius(radius * factor))
        }
        fun inscription(text: String, x: Float, y: Float, fontSize: Float, color: Color, weight: FontWeight) {
            val layout = measure.measure(text, TextStyle(
                color = color,
                fontFamily = FontFamily.SansSerif,
                fontWeight = weight,
                fontSize = (fontSize * factor / density / fontScale).sp,
            ))
            val anchor = point(x, y)
            drawText(layout, topLeft = Offset(anchor.x - layout.size.width / 2f, anchor.y - layout.size.height / 2f))
        }
        val center = point(225f, 225f)
        drawCircle(Brush.linearGradient(listOf(Color(0xFF808B80), Color(0xFF333B34), Color(0xFF101510))), 243f * factor, center)
        drawCircle(Color(0xFF0A0D0A), 233f * factor, center)
        drawCircle(if (ambient) Color.Black else Color(0xFF0D110E), 225f * factor, center)
        if (!ambient) {
            drawCircle(Color(0xFF121713), 189f * factor, center)
            for (index in 0 until 12) {
                val highlight = index in listOf(0, 3, 6, 9)
                drawArc(
                    if (highlight) palette.color else Color(0xFF424C42),
                    index * 30f - 88f, 25f, useCenter = false,
                    topLeft = point(24f, 24f), size = Size(402f * factor, 402f * factor),
                    style = androidx.compose.ui.graphics.drawscope.Stroke((if (highlight) 4f else 3f) * factor),
                )
            }
            block(78f,124f,294f,183f, Color(0xFF191F19),24f)
            block(99f,148f,252f,1f,Line)
            block(105f,280f,240f,1f,Line)
            block(114f,270f,47f,4f,palette.color,2f)
            block(288f,270f,47f,4f,Line,2f)
            block(115f,317f,220f,57f,Color(0xFF222B23),10f)
            block(224f,325f,2f,42f,Line,1f)
            block(217f,394f,16f,3f,palette.color,1f)
            inscription("XB",225f,79f,29f,palette.color,FontWeight.Bold)
            inscription("WED 2",225f,173f,22f,Muted,FontWeight.Medium)
            inscription("72%",166f,338f,23f,Light,FontWeight.Bold)
            inscription("8,462",285f,338f,23f,Light,FontWeight.Bold)
            inscription("BATTERY",166f,359f,12f,Muted,FontWeight.Normal)
            inscription("STEPS",285f,359f,12f,Muted,FontWeight.Normal)
        }
        inscription("10:08",225f,225f,76f,if (ambient) Color(0xFFACB9AB) else Light,FontWeight.Bold)
    }
}
