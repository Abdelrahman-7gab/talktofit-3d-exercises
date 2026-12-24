package app.talktofit.exerciseplayer

import android.content.res.AssetManager
import java.io.File
import java.io.IOException

/**
 * The `data` folder of this repository, or a copy with only the exercises you need.
 *
 * Its functions read files, so call them away from the main thread.
 */
class ExerciseLibrary private constructor(private val read: (path: String) -> ByteArray) {
    constructor(folder: File) : this({ File(folder, it).readBytes() })

    /** [folder] is the place of `catalog.json` in the assets of the app. Empty when it is at the top. */
    constructor(assets: AssetManager, folder: String = "") : this({ path ->
        assets.open(if (folder.isEmpty()) path else "$folder/$path").use { it.readBytes() }
    })

    @Throws(IOException::class)
    fun exercises(): List<Exercise> = Exercise.list(read("catalog.json").decodeToString())

    internal fun picture(sex: ExerciseSex) = read("skins/${sex.key}.jpg")

    internal fun files(id: String, sex: ExerciseSex): ClipFiles {
        val clip = Asset.clip(read("clips/$id-${sex.key}.bin"))
        val header = clip.header
        val rig = shared("rigs", header.rig)
        if (rig.hash() != header.rigHash) throw IOException("$id was made for another rig")
        val names = listOfNotNull(header.stationary, header.prop) + header.pieces.map { it.name } + header.rigid
        return ClipFiles(clip, rig, names.distinct().associateWith { shared("equipment", it) })
    }

    private fun shared(folder: String, name: String) =
        Asset.shared(read("$folder/$name.json").decodeToString(), read("$folder/$name.bin"))
}

/** [equipment] is everything else the clip needs, by name. */
internal class ClipFiles(val clip: Asset, val rig: Asset, val equipment: Map<String, Asset>)

internal val ExerciseSex.key get() = name.lowercase()
