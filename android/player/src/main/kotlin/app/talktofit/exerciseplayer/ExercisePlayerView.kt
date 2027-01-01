package app.talktofit.exerciseplayer

import android.animation.ValueAnimator
import android.annotation.SuppressLint
import android.content.Context
import android.graphics.Color
import android.opengl.GLSurfaceView
import android.os.Build
import android.util.AttributeSet
import android.view.GestureDetector
import android.view.MotionEvent
import android.view.ScaleGestureDetector
import android.view.Surface
import android.view.SurfaceHolder
import androidx.annotation.ColorInt
import java.util.concurrent.Executors
import javax.microedition.khronos.egl.EGL10
import javax.microedition.khronos.egl.EGLConfig
import javax.microedition.khronos.egl.EGLDisplay

/** Plays one exercise. Drag to turn, pinch to zoom, tap a muscle to show only that one. */
class ExercisePlayerView @JvmOverloads constructor(context: Context, attributes: AttributeSet? = null) : GLSurfaceView(context, attributes) {
    /** The exercise is on screen. */
    var onReady: (() -> Unit)? = null
    var onError: ((Exception) -> Unit)? = null

    /** A tap on the body: 1 is the first muscle of the exercise, 0 is none. */
    var onMuscle: ((Int) -> Unit)? = null
    var onFrame: ((Int) -> Unit)? = null

    var playing = true
        set(value) {
            field = value
            change { playback.playing = value }
        }
    var speed = 1f
        set(value) {
            field = value
            change { playback.speed = value }
        }
    var theme = ExerciseTheme.SOFT_BLUE
        set(value) {
            field = value
            change { theme = value }
        }

    /** Colour of the working muscles. */
    @get:ColorInt
    @setparam:ColorInt
    var accent = Color.rgb(0xff, 0x5a, 0x4e)
        set(value) {
            field = value
            change { accent = value and 0xffffff }
        }

    /** Shows one muscle, or all of them with 0. */
    var muscle = 0
        set(value) {
            if (field == value) return
            field = value
            change { muscle = value }
        }

    /** The frame on screen. */
    var frame = 0
        private set

    private val stage = Stage(object : Stage.Events {
        private var shown: Scene? = null
        private var frame = -1
        override fun onDrawn(scene: Scene?, frame: Int) {
            if (scene == null || scene === shown && frame == this.frame) return
            val first = scene !== shown
            shown = scene
            this.frame = frame
            post {
                if (first) onReady?.invoke()
                this@ExercisePlayerView.frame = frame
                onFrame?.invoke(frame)
            }
        }

        override fun onFailed(error: Exception) {
            post { onError?.invoke(error) }
        }

        override fun drawAgain() = requestRender()
    })
    private var request = 0
    private var picture: Pair<ExerciseSex, Picture>? = null

    private val pinch = ScaleGestureDetector(context, object : ScaleGestureDetector.SimpleOnScaleGestureListener() {
        override fun onScale(detector: ScaleGestureDetector): Boolean {
            val by = detector.scaleFactor
            change { playback.camera.zoom(by) }
            return true
        }
    })
    private val drag = GestureDetector(context, object : GestureDetector.SimpleOnGestureListener() {
        override fun onDown(event: MotionEvent) = true

        override fun onScroll(from: MotionEvent?, to: MotionEvent, x: Float, y: Float): Boolean {
            if (to.pointerCount > 1 || pinch.isInProgress) return false
            val turn = 0.013f / resources.displayMetrics.density
            change { playback.camera.drag(yaw = -x * turn, pitch = -y * turn) }
            return true
        }

        override fun onSingleTapUp(event: MotionEvent): Boolean {
            performClick()
            val (x, y) = event.x to event.y
            change {
                val hit = hit(x, y)
                post {
                    muscle = if (hit == muscle) 0 else hit
                    onMuscle?.invoke(muscle)
                }
            }
            return true
        }
    })

    init {
        setEGLContextClientVersion(3)
        setEGLConfigChooser(::chooseConfig)
        preserveEGLContextOnPause = true
        setRenderer(stage)
        renderMode = RENDERMODE_WHEN_DIRTY
        change { playback.still = !ValueAnimator.areAnimatorsEnabled() }
    }

    /** Loads an exercise and starts it. A second call replaces the first. */
    fun load(exercise: Exercise, sex: ExerciseSex, library: ExerciseLibrary) {
        val id = ++request
        val known = picture?.takeIf { it.first == sex }?.second
        muscle = 0
        contentDescription = exercise.name
        LOADER.execute {
            try {
                val scene = Scene(
                    library.files(exercise.id, sex),
                    known ?: Picture.decode(library.picture(sex)),
                    exercise.muscles.map { 0.8f * it.share },
                )
                post {
                    if (id != request) return@post
                    picture = sex to scene.picture
                    change { show(scene) }
                }
            } catch (error: Exception) {
                post { if (id == request) onError?.invoke(error) }
            }
        }
    }

    fun seek(frame: Int) = change { seek(frame) }

    /**
     * Moves the camera to a mistake and marks its place. With [wrong] false it stays there and shows the good form.
     * Null goes back to the whole body.
     */
    fun compare(mistake: Exercise.Mistake?, wrong: Boolean = true) = change { compare(mistake, wrong) }

    @SuppressLint("ClickableViewAccessibility") // The drag detector calls performClick.
    override fun onTouchEvent(event: MotionEvent): Boolean {
        if (event.actionMasked == MotionEvent.ACTION_DOWN) {
            // A list around the player must not scroll while the body turns.
            parent?.requestDisallowInterceptTouchEvent(true)
            change { playback.camera.takeControl() }
        }
        pinch.onTouchEvent(event)
        drag.onTouchEvent(event)
        return true
    }

    override fun surfaceChanged(holder: SurfaceHolder, format: Int, width: Int, height: Int) {
        super.surfaceChanged(holder, format, width, height)
        // The clips have 30 frames per second. A screen with 120 would only use up the battery.
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            holder.surface.setFrameRate(60f, Surface.FRAME_RATE_COMPATIBILITY_DEFAULT)
        }
    }

    private fun change(what: Stage.() -> Unit) {
        queueEvent { stage.what() }
        requestRender()
    }

    private companion object {
        val LOADER = Executors.newSingleThreadExecutor { Thread(it, "ExercisePlayer").apply { isDaemon = true } }

        /** With smooth edges if the phone can do it. */
        fun chooseConfig(egl: EGL10, display: EGLDisplay): EGLConfig {
            for (samples in listOf(4, 2, 0)) {
                val wish = intArrayOf(
                    EGL10.EGL_RED_SIZE, 8, EGL10.EGL_GREEN_SIZE, 8, EGL10.EGL_BLUE_SIZE, 8, EGL10.EGL_DEPTH_SIZE, 24,
                    EGL10.EGL_RENDERABLE_TYPE, 0x40, // OpenGL ES 3
                    EGL10.EGL_SAMPLE_BUFFERS, if (samples > 0) 1 else 0, EGL10.EGL_SAMPLES, samples,
                    EGL10.EGL_NONE,
                )
                val found = arrayOfNulls<EGLConfig>(1)
                val count = IntArray(1)
                if (egl.eglChooseConfig(display, wish, found, 1, count) && count[0] > 0) return found[0]!!
            }
            throw IllegalArgumentException("This device has no OpenGL ES 3")
        }
    }
}
