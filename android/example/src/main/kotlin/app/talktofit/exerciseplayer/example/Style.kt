package app.talktofit.exerciseplayer.example

import androidx.compose.animation.animateColorAsState
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.defaultMinSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

// The same colours as the page of the web player.
val Page = Color(0xfff4f6f8)
val Panel = Color.White
val Ink = Color(0xff17202b)
val Quiet = Color(0xff5c6876)
val Line = Color(0xffdde3ea)
val Accent = Color(0xffd8382c)
val Good = Color(0xff0a7d47)
val Body = TextStyle(Ink, 16.sp)
val Rounded = RoundedCornerShape(14.dp)

/** A white shape with round ends and a thin line around it. */
fun Modifier.panel(fill: Color = Panel, line: Color = Line) = clip(CircleShape).background(fill).border(1.dp, line, CircleShape)

@Composable
fun Pill(text: String, active: Boolean, modifier: Modifier = Modifier, color: Color = Ink, label: String = text, onClick: () -> Unit) {
    val fill by animateColorAsState(if (active) color else Panel)
    Box(
        modifier.panel(fill, if (active) fill else Line).selectable(active, onClick = onClick)
            .defaultMinSize(minWidth = 40.dp, minHeight = 40.dp).padding(horizontal = 15.dp)
            .semantics { contentDescription = label },
        Alignment.Center,
    ) {
        Text(text, color = if (active) Panel else Ink, fontSize = 15.sp, maxLines = 1)
    }
}
