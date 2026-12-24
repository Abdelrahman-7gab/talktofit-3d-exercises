package app.talktofit.exerciseplayer

import org.json.JSONArray
import org.json.JSONException
import org.json.JSONObject
import java.io.IOException
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.security.MessageDigest

internal class Framing(json: JSONObject) {
    val center = json.getJSONArray("center").floats()
    val from = json.getJSONArray("from").floats()
    val height = json.getDouble("height").toFloat()
    val width = json.getDouble("width").toFloat()
    val radius = json.optDouble("radius", 0.0).toFloat()
}

/** A machine that stands still: position, and turn as a quaternion. */
internal class Piece(json: JSONArray) {
    val name: String = json.getString(0)
    val place = FloatArray(7) { json.getDouble(it + 1).toFloat() }
}

/** See docs/FORMAT.md. */
internal class Header(json: JSONObject) {
    val layout = json.getJSONObject("layout").map { getJSONArray(it).ints() }
    val counts = json.getJSONArray("counts").ints()
    val colors = json.getJSONArray("colors").ints()
    val joints = json.optJSONArray("joints")?.strings().orEmpty()

    // The rest is only in clips.
    val rig: String = json.optString("rig")
    val rigHash: String = json.optString("rigHash")
    val fps = json.optInt("fps", 30)
    val paths = json.optJSONObject("paths")?.map { getString(it) }.orEmpty()
    val timings = json.optJSONObject("timings")?.map { getString(it) }.orEmpty()
    val offsets = json.optJSONArray("offsets")?.strings().orEmpty()
    val overheadSwitch = json.text("overheadSwitch")
    val prop = json.text("prop")
    val propJoints = json.optJSONArray("propJoints")?.strings().orEmpty()
    val stationary = json.text("stationary")
    val pieces = json.optJSONArray("pieces")?.let { list -> List(list.length()) { Piece(list.getJSONArray(it)) } }.orEmpty()

    /** Machine parts that move as they are. Their places are in the section "<path>Rigid". */
    val rigid = json.optJSONArray("rigid")?.strings().orEmpty()

    /** Height of a water surface. */
    val water = if (json.has("water")) json.getDouble("water").toFloat() else null
    val parts = json.optJSONArray("parts")?.arrays().orEmpty()
    val shadows = json.optJSONArray("shadows")?.arrays().orEmpty()
    val bounds = json.optJSONArray("bounds")?.arrays()
    val camera = json.optJSONObject("camera")?.let(::Framing)
    val guides = json.optJSONObject("guides")?.map { Framing(getJSONObject(it)) }.orEmpty()
}

internal class Asset private constructor(val header: Header, private val bytes: ByteArray, private val start: Int) {
    operator fun contains(key: String) = key in header.layout

    fun floats(key: String): FloatArray {
        val part = section(key, 4).asFloatBuffer()
        return FloatArray(part.remaining()).also(part::get)
    }

    /** Numbers of two bytes without a sign. */
    fun shorts(key: String): IntArray {
        val part = section(key, 2).asShortBuffer()
        return IntArray(part.remaining()) { part[it].toInt() and 0xffff }
    }

    fun bytes(key: String): ByteArray {
        val part = section(key, 1)
        return ByteArray(part.remaining()).also(part::get)
    }

    fun hash() = MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }

    private fun section(key: String, unit: Int): ByteBuffer {
        val (offset, size) = header.layout[key] ?: throw IOException("Missing section \"$key\"")
        if (offset < 0 || size < 0 || size % unit != 0 || start.toLong() + offset + size > bytes.size) {
            throw IOException("Damaged section \"$key\"")
        }
        return ByteBuffer.wrap(bytes, start + offset, size).slice().order(ByteOrder.LITTLE_ENDIAN)
    }

    companion object {
        /** A clip is one file: "TTF1", the payload offset, a JSON header, the payload. */
        fun clip(bytes: ByteArray): Asset {
            if (bytes.size < 16 || String(bytes, 0, 4, Charsets.ISO_8859_1) != "TTF1") throw IOException("Not a TTF1 clip")
            val start = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN).getInt(4)
            if (start < 16 || start % 16 != 0 || start >= bytes.size) throw IOException("Damaged TTF1 clip")
            return Asset(header(String(bytes, 8, start - 8, Charsets.UTF_8)), bytes, start)
        }

        /** A rig or a piece of equipment has its header in a file of its own. */
        fun shared(json: String, bytes: ByteArray) = Asset(header(json), bytes, 0)

        private fun header(json: String) = try {
            Header(JSONObject(json)).also { require(it.counts.size == it.colors.size && it.layout.values.all { span -> span.size == 2 }) }
        } catch (error: JSONException) {
            throw IOException("Damaged header", error)
        } catch (error: IllegalArgumentException) {
            throw IOException("Damaged header", error)
        }
    }
}

internal fun JSONArray.objects() = List(length()) { getJSONObject(it) }
private fun JSONArray.arrays() = List(length()) { getJSONArray(it).floats() }
private fun JSONArray.strings() = List(length()) { getString(it) }
private fun JSONArray.ints() = IntArray(length()) { getInt(it) }
private fun JSONArray.floats() = FloatArray(length()) { getDouble(it).toFloat() }
private fun JSONObject.text(key: String) = if (has(key)) getString(key) else null
private fun <T> JSONObject.map(value: JSONObject.(String) -> T) = keys().asSequence().associateWith { value(it) }
