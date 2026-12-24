package app.talktofit.exerciseplayer.example

import android.graphics.Color.TRANSPARENT
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.talktofit.exerciseplayer.Exercise
import app.talktofit.exerciseplayer.ExerciseLibrary
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class ExampleActivity : ComponentActivity() {
    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        val bars = SystemBarStyle.light(TRANSPARENT, TRANSPARENT)
        enableEdgeToEdge(bars, bars)
        val library = ExerciseLibrary(assets)
        setContent { Example(library) }
    }
}

@Composable
private fun Example(library: ExerciseLibrary) {
    val exercises by produceState(emptyList<Exercise>()) {
        value = withContext(Dispatchers.IO) { library.exercises() }
    }
    var open by remember { mutableStateOf<Exercise?>(null) }
    var search by remember { mutableStateOf("") }
    val list = rememberLazyListState()
    val shown = remember(exercises, search) { exercises.filter { it.name.contains(search.trim(), ignoreCase = true) } }
    Box(Modifier.fillMaxSize().background(Page)) {
        val exercise = open
        if (exercise == null) {
            Column(Modifier.safeDrawingPadding()) {
                Column(Modifier.padding(horizontal = 20.dp), Arrangement.spacedBy(12.dp)) {
                    Text("3D Exercises", Modifier.padding(top = 16.dp), Ink, fontSize = 28.sp, fontWeight = FontWeight.Bold)
                    SearchField(search) { search = it }
                    Text(if (shown.size == 1) "1 exercise" else "${shown.size} exercises", color = Quiet, fontSize = 13.sp)
                }
                LazyColumn(Modifier.padding(horizontal = 8.dp), list) {
                    items(shown, key = { it.id }) {
                        Text(
                            it.name,
                            Modifier.fillMaxWidth().clip(Rounded).clickable { open = it }.padding(horizontal = 12.dp, vertical = 13.dp),
                            Ink, fontSize = 16.sp, maxLines = 1, overflow = TextOverflow.Ellipsis,
                        )
                    }
                }
            }
        } else {
            BackHandler { open = null }
            fun step(by: Int) {
                val from = shown.ifEmpty { exercises }
                open = from[(from.indexOf(exercise) + by).mod(from.size)]
            }
            ExerciseScreen(exercise, library, onPrevious = { step(-1) }, onNext = { step(1) })
        }
    }
}

@Composable
private fun SearchField(text: String, onChange: (String) -> Unit) {
    BasicTextField(
        text, onChange, Modifier.fillMaxWidth(), textStyle = Body, singleLine = true, cursorBrush = SolidColor(Accent),
        decorationBox = { field ->
            Box(Modifier.panel().padding(horizontal = 18.dp, vertical = 13.dp)) {
                if (text.isEmpty()) Text("Search", color = Quiet, fontSize = 16.sp)
                field()
            }
        },
    )
}
