import ExercisePlayer
import SwiftUI

@main
struct ExampleApp: App {
  var body: some Scene {
    WindowGroup { ExerciseList() }
  }
}

struct ExerciseList: View {
  // The data folder is added to the app as a folder, so its structure is kept.
  private let library = ExerciseLibrary(folder: Bundle.main.resourceURL!.appending(path: "data"))
  @State private var exercises: [Exercise] = []
  @State private var search = ""

  private var shown: [Exercise] {
    search.isEmpty ? exercises : exercises.filter { $0.name.localizedStandardContains(search) }
  }

  var body: some View {
    NavigationStack {
      List(shown) { exercise in
        NavigationLink(exercise.name, value: exercise)
      }
      .navigationTitle("3D Exercises")
      .navigationDestination(for: Exercise.self) { ExerciseDetail(exercise: $0, library: library) }
      .searchable(text: $search)
    }
    .task { exercises = (try? library.exercises()) ?? [] }
  }
}

struct ExerciseDetail: View {
  let exercise: Exercise
  let library: ExerciseLibrary
  @Environment(\.colorScheme) private var scheme
  @State private var sex = ExerciseSex.male
  @State private var playing = true
  @State private var mistake: Exercise.Mistake?
  @State private var wrong = true

  var body: some View {
    ExercisePlayer(exercise, sex: sex, library: library, playing: playing, mistake: mistake, wrong: wrong,
                   theme: scheme == .dark ? .dark : .softBlue)
      .ignoresSafeArea(edges: .bottom)
      .safeAreaInset(edge: .bottom) {
        VStack(spacing: 12) {
          ScrollView(.horizontal) {
            HStack {
              ForEach(exercise.mistakes) { item in
                Button(label(for: item)) { pick(item) }
                  .buttonStyle(.borderedProminent)
                  .tint(item != mistake ? .gray : wrong ? .red : .green)
              }
            }
            .padding(.horizontal)
          }
          .scrollIndicators(.hidden)
          HStack {
            Button(playing ? "Pause" : "Play") { playing.toggle() }.buttonStyle(.bordered)
            Picker("Body", selection: $sex) {
              Text("Male").tag(ExerciseSex.male)
              Text("Female").tag(ExerciseSex.female)
            }
            .pickerStyle(.segmented)
          }
          .padding(.horizontal)
        }
        .padding(.bottom)
      }
      .navigationTitle(exercise.name)
      .navigationBarTitleDisplayMode(.inline)
  }

  private func label(for item: Exercise.Mistake) -> String {
    item != mistake ? item.label : "\(item.label): \(wrong ? "mistake" : "good form")"
  }

  /// The mistake first, then the good form, then the whole body again.
  private func pick(_ item: Exercise.Mistake) {
    if item != mistake { (mistake, wrong) = (item, true) }
    else if wrong { wrong = false }
    else { mistake = nil }
  }
}
