package app.talktofit.exerciseplayer.example

import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Slider
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.talktofit.exerciseplayer.Exercise
import app.talktofit.exerciseplayer.ExerciseLibrary
import app.talktofit.exerciseplayer.ExercisePlayer
import app.talktofit.exerciseplayer.ExerciseSex
import app.talktofit.exerciseplayer.ExerciseTheme

@Composable
fun ExerciseScreen(exercise: Exercise, library: ExerciseLibrary, onPrevious: () -> Unit, onNext: () -> Unit) {
    var sex by remember { mutableStateOf(ExerciseSex.MALE) }
    var playing by remember { mutableStateOf(true) }
    var speed by remember { mutableFloatStateOf(1f) }
    var frame by remember(exercise) { mutableIntStateOf(0) }
    var goTo by remember(exercise) { mutableStateOf<Int?>(null) }
    var muscle by remember(exercise) { mutableIntStateOf(0) }
    var mistake by remember(exercise) { mutableStateOf<Exercise.Mistake?>(null) }
    var wrong by remember(exercise) { mutableStateOf(true) }
    var error by remember(exercise) { mutableStateOf<String?>(null) }

    /** The mistake first, then the good form, then the whole body again. */
    fun pick(item: Exercise.Mistake) {
        if (item != mistake) {
            mistake = item
            wrong = true
        } else if (wrong) wrong = false else mistake = null
    }

    Column(Modifier.fillMaxSize().safeDrawingPadding()) {
        Row(Modifier.padding(start = 20.dp, top = 12.dp, end = 20.dp, bottom = 10.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) {
            Text(
                exercise.name, Modifier.weight(1f), Ink, fontSize = 22.sp, fontWeight = FontWeight.Bold, lineHeight = 27.sp,
                maxLines = 2, overflow = TextOverflow.Ellipsis,
            )
            Row(Modifier.panel()) {
                for (body in ExerciseSex.entries) {
                    Pill(if (body == ExerciseSex.MALE) "Male" else "Female", sex == body) { sex = body }
                }
            }
        }
        Pills {
            exercise.muscles.forEachIndexed { i, item ->
                Pill(item.name, muscle == i + 1, color = Accent) { muscle = if (muscle == i + 1) 0 else i + 1 }
            }
        }
        Box(Modifier.weight(1f).fillMaxWidth()) {
            ExercisePlayer(
                exercise, library, Modifier.fillMaxSize(),
                sex = sex, playing = playing, speed = speed, frame = goTo, mistake = mistake, wrong = wrong, muscle = muscle,
                theme = ExerciseTheme.LIGHT,
                onMuscle = { muscle = it }, onFrame = { frame = it }, onError = { error = it.message ?: "$it" },
            )
            // The floor ends softly above the buttons.
            Box(Modifier.align(Alignment.BottomCenter).fillMaxWidth().height(40.dp).background(Brush.verticalGradient(listOf(Page.copy(alpha = 0f), Page))))
        }
        error?.let { Text(it, Modifier.padding(20.dp), Accent) }
        Pills {
            for (item in exercise.mistakes) {
                val active = item == mistake
                val text = if (!active) item.label else "${item.label}: ${if (wrong) "mistake" else "good form"}"
                Pill(text, active, color = if (wrong) Accent else Good) { pick(item) }
            }
        }
        Row(
            Modifier.padding(horizontal = 16.dp, vertical = 12.dp).fillMaxWidth().shadow(6.dp, CircleShape, ambientColor = Line, spotColor = Quiet)
                .panel().padding(8.dp),
            Arrangement.spacedBy(6.dp), Alignment.CenterVertically,
        ) {
            Pill("‹", false, label = "Previous exercise", onClick = onPrevious)
            Pill(if (playing) "Pause" else "Play", false, Modifier.width(76.dp)) {
                playing = !playing
                goTo = null
            }
            Pill("›", false, label = "Next exercise", onClick = onNext)
            Timeline(frame, exercise.frames, Modifier.weight(1f)) {
                playing = false
                goTo = it
            }
            Pill(if (speed == 1f) "1×" else "0.5×", false, label = "Speed") { speed = if (speed == 1f) 0.5f else 1f }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun Timeline(frame: Int, frames: Int, modifier: Modifier, onSeek: (Int) -> Unit) {
    Slider(
        frame.toFloat(), { onSeek(it.toInt()) }, modifier.padding(horizontal = 4.dp), valueRange = 0f..(frames - 1).toFloat(),
        thumb = { Box(Modifier.size(18.dp).shadow(2.dp, CircleShape).background(Panel, CircleShape).padding(3.dp).background(Accent, CircleShape)) },
        track = {
            Box(Modifier.fillMaxWidth().height(4.dp).background(Line, CircleShape)) {
                Box(Modifier.fillMaxWidth(frame / (frames - 1f)).height(4.dp).background(Accent, CircleShape))
            }
        },
    )
}

@Composable
private fun Pills(content: @Composable () -> Unit) {
    Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(horizontal = 20.dp), Arrangement.spacedBy(8.dp)) { content() }
}
