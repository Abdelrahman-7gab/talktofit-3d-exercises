package app.talktofit.exerciseplayer

import android.opengl.EGL14.*
import android.opengl.EGLConfig
import android.opengl.GLES30.*
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import kotlin.math.abs

/** The graphics card has to move the body to the same place as [Skin.bend]. */
@RunWith(AndroidJUnit4::class)
class GraphicsTest {
    private val library = ExerciseLibrary(InstrumentationRegistry.getInstrumentation().context.assets)

    @Test
    fun movesTheBodyLikeTheProcessor() {
        openGraphics()
        val kit = Body.Kit()
        assertTrue("This device cannot draw into textures of floats", kit.floats)
        val exercises = library.exercises()
        for ((i, exercise) in exercises.filterIndexed { i, _ -> i % 20 == 0 }.withIndex()) {
            val sex = ExerciseSex.entries[i % 2]
            val scene = library.files(exercise.id, sex).let { Scene(it, Picture(1, 1, direct(1)), emptyList()) }
            val body = Body(scene.skin, scene.picture, kit)
            for (mode in listOf("good") + exercise.mistakes.map { it.id }) {
                scene.skin.pose(exercise.frames / 3, mapOf("good" to 0.3f, mode to 0.7f).let { if (mode == "good") GOOD else it })
                scene.skin.bend()
                // The second round is for phones that move the vertices on the processor.
                for (slow in listOf(false, true)) {
                    body.slow = slow
                    body.update()
                    assertClose("${exercise.id} $mode $slow points", scene.skin.points, read(body.points, scene.skin.spans.size), 0.0002f)
                    assertClose("${exercise.id} $mode $slow normals", scene.skin.normals, read(body.normals, scene.skin.spans.size), 0.05f)
                }
            }
            body.release()
            assertEquals(exercise.id, GL_NO_ERROR, glGetError())
        }
    }

    private fun assertClose(what: String, expected: FloatArray, found: FloatArray, limit: Float) {
        // A few vertices in the folds have no clear normal.
        val far = expected.indices.count { !(abs(expected[it] - found[it]) < limit) }
        assertTrue("$what: $far of ${expected.size} numbers are off", far <= expected.size / 2000)
    }

    private fun read(texture: Int, count: Int): FloatArray {
        val target = target(texture)
        val rows = (count + Shaders.SKIN_WIDTH - 1) / Shaders.SKIN_WIDTH
        val data = direct(16 * Shaders.SKIN_WIDTH * rows)
        glReadPixels(0, 0, Shaders.SKIN_WIDTH, rows, GL_RGBA, GL_FLOAT, data)
        glBindFramebuffer(GL_FRAMEBUFFER, 0)
        glDeleteFramebuffers(1, intArrayOf(target), 0)
        return FloatArray(3 * count) { data.getFloat(16 * (it / 3) + 4 * (it % 3)) }
    }

    private fun openGraphics() {
        val display = eglGetDisplay(EGL_DEFAULT_DISPLAY)
        eglInitialize(display, IntArray(2), 0, IntArray(2), 1)
        val configs = arrayOfNulls<EGLConfig>(1)
        eglChooseConfig(display, intArrayOf(EGL_RENDERABLE_TYPE, 0x40, EGL_SURFACE_TYPE, EGL_PBUFFER_BIT, EGL_NONE), 0, configs, 0, 1, IntArray(1), 0)
        val context = eglCreateContext(display, configs[0], EGL_NO_CONTEXT, intArrayOf(EGL_CONTEXT_CLIENT_VERSION, 3, EGL_NONE), 0)
        val surface = eglCreatePbufferSurface(display, configs[0], intArrayOf(EGL_WIDTH, 1, EGL_HEIGHT, 1, EGL_NONE), 0)
        assertTrue(eglMakeCurrent(display, surface, surface, context))
    }
}
