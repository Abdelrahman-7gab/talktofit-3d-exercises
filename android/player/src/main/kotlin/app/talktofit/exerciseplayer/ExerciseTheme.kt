package app.talktofit.exerciseplayer

/** Colours of the body, the light and the backdrop. */
enum class ExerciseTheme(internal val halo: Int, internal val middle: Int, internal val edge: Int, internal val rim: Int, internal val body: Int) {
    /** One plain colour, like the web player. */
    LIGHT(halo = 0xf4f6f8, middle = 0xf4f6f8, edge = 0xf4f6f8, rim = 0xffffff, body = 0xcad5e1),
    SOFT_BLUE(halo = 0xffffff, middle = 0xe2ecfa, edge = 0xeff4fa, rim = 0x73b0ff, body = 0xcad5e1),
    SOFT_PINK(halo = 0xffdeea, middle = 0xf5c2d6, edge = 0xecafc3, rim = 0xffa0cb, body = 0xded5d9),
    SILVER(halo = 0xffffff, middle = 0xd3d8df, edge = 0xe9ebee, rim = 0xdfe9f3, body = 0xd3d7dd),
    DARK(halo = 0x293f65, middle = 0x192944, edge = 0x101724, rim = 0x73b0ff, body = 0xcad5e1),
    DARKEST(halo = 0x39393b, middle = 0x19191a, edge = 0x000000, rim = 0xffffff, body = 0xccccce),
}
