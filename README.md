# Advanced Sorting Algorithm Visualizer

[![Tests](https://github.com/Spolkip/SortingAlgorithms/actions/workflows/tests.yml/badge.svg)](https://github.com/Spolkip/SortingAlgorithms/actions/workflows/tests.yml)

A Python and Tkinter desktop app for learning how sorting algorithms work. Watch values move, step through a sort one frame at a time, and compare how different algorithms handle the same input.

![The sorting visualizer with Bubble Sort selected, numeric bars on the left, and pseudocode on the right](docs/screenshots/sorting-visualizer.png)

[Getting started](#getting-started) · [First run](#your-first-sort) · [Settings](#settings-and-controls) · [Console and results](#console-and-results) · [Learning tools](#learning-tools)

## Why I built this

This project grew out of a class assignment to implement and compare sorting algorithms. I wanted to take the assignment further by making it easier to see how each algorithm works and why different inputs change the results. I added step-by-step animation, side-by-side comparisons, pseudocode, and complexity views so others could use it to learn and experiment, too.

## Getting started

You need Git and a Python 3 installation with Tkinter. Run `python -m tkinter` to check that Tkinter can open a window. On Linux, install your distribution's Tkinter package if the check fails.

```bash
git clone https://github.com/Spolkip/SortingAlgorithms.git
cd SortingAlgorithms
python main_app.py
```

Use `python3` if that is how you launch Python on your system. The basic visualizer uses the standard library. To enable image loading and MIDI sound, install both optional packages from [requirements.txt](requirements.txt).

```bash
python -m pip install -r requirements.txt
```

| Optional feature | Install | What you need |
| --- | --- | --- |
| Image loading | `python -m pip install Pillow` | A JPG, PNG, or BMP file |
| Sound | `python -m pip install pygame` | A default MIDI output device |

## Your first sort

1. Select **Bubble Sort**, **Ascending**, and **Bars**.
2. Set **Pattern** to **Custom** and enter `4, 1, 3, 2`. Leave **Show Values** on so you can read each bar.
3. Turn on **Step Mode** before clicking **Start**. Press **Step** to advance one frame at a time. Watch the highlighted pair and predict whether it will swap.
4. Open **Console** to see messages about the swaps. Use **Back** to revisit the previous frame. The bars finish in the order `1, 2, 3, 4`.
5. To see the same sort run continuously, re-enter the input with **Gen**, turn off **Step Mode**, and click **Start**. After it finishes, use **Replay** or drag the **Timeline** to revisit the recorded frames.

## Settings and controls

| Control | What it does |
| --- | --- |
| **Algorithm** | Choose a sort. Use **ℹ** for its description, complexity, and stability, or **Wiki** for further reading. |
| **Order** | Sort from smallest to largest (**Ascending**) or largest to smallest (**Descending**). |
| **Display** | Choose **Bars**, **Dots**, **Lines**, **Color Gradient**, **Rainbow Bars**, **Circular**, **Image Pixels**, or **Isometric 3D**. |
| **Pattern** and **Gen** | Generate **Random**, **Sorted**, **Reversed**, **Nearly Sorted**, or **Few Unique** data. **Custom** accepts comma-separated integers. |
| **Size** | Set the length of the next generated array, from 2 to 200 values. Click **Gen** to apply it. |
| **Speed** | Set the pace of animation and replay. Higher slider values give shorter delays between frames. |
| **Start**, **Pause**, **Stop**, **Reset** | Run or pause the sort, stop an active run and restore its starting array, or reset with a fresh random array. |
| **Step Mode**, **Step**, **Back** | Start a manual run, advance a frame, or revisit a previous frame. |
| **Theme**, **Show Values**, **Sound** | Toggle the light or dark theme, show numeric labels on bars, or play MIDI notes for highlighted values when sound is available. |
| **Load Image** | Scramble an image into a 64 × 64 pixel grid. Try **Merge Sort** to arrange the pixels by brightness. |

**Keyboard shortcuts** · `Space` pauses or resumes. `S` advances in Step Mode. `R` resets, `G` generates random data, and `1`–`9` select the first nine algorithms.

### Available algorithms

- **Start and Tourney** run Bubble Sort, Insertion Sort, Selection Sort, Merge Sort, Quick Sort, Heap Sort, Shell Sort, Radix Sort, and Counting Sort.
- **Compare** supports those nine plus Bogo Sort, Cocktail Shaker Sort, Gnome Sort, and Tim Sort. Try Bogo Sort only with tiny inputs.

## Console and results

The **Console** tab shows timestamped messages for array generation, sorting actions, completion, and errors. The counters above the canvas show elapsed time, comparisons, swaps, and accesses.

The counters reflect the operations instrumented by each algorithm. **Comparisons** tracks ordering checks between values. Counting Sort and Radix Sort use buckets in their sorting passes, so those passes report zero comparisons. **Swaps** also counts moves or placements in algorithms that build or merge an output. Access counts depend on which arrays each algorithm instruments.

Radix Sort accepts signed integers. Counting Sort uses Merge Sort when the value range needs more than 4,096 buckets. Bogo Sort reports the run as incomplete if the array is still unsorted after 500 shuffles.

- **Compare** animates two algorithms side by side on copies of the same starting array. Enter two names separated by a comma, such as `Bubble Sort, Merge Sort`.
- **Tourney** runs the nine standard algorithms on copies of the current array and prints a ranking by elapsed time, along with comparison counts. Timings vary with the machine and input.
- **Export** saves completed continuous runs as CSV with the timestamp, algorithm, order, array size, elapsed seconds, comparisons, swaps, and accesses.

![Console tab showing a nine-algorithm tournament ranking with elapsed milliseconds and comparison counts](docs/screenshots/tournament-console.png)

## Learning tools

| Pseudocode | Complexity |
| --- | --- |
| ![Bubble Sort pseudocode showing adjacent comparisons and swaps](docs/screenshots/pseudocode.png) | ![Bubble Sort complexity tab showing O(n squared) time and O(1) space](docs/screenshots/complexity.png) |
| Read the selected algorithm's steps alongside the animation. In Step Mode, the tab highlights pseudocode as you advance. | Look up time and space complexity in the tab, and use the graph below the canvas to explore growth rates. |

Open **Variables** during a run to inspect available values from the sorting generator. For an experiment, use **Compare** to watch Bubble Sort and Merge Sort on a **Reversed** array. Then repeat with **Nearly Sorted** data and use **Tourney** to see how the comparison counts change.

The **Tools** menu also includes three experiments.

- **Empirical Big-O Grapher** plots operation counts for two algorithms across several input sizes.
- **Pathfinding 2D** lets you place walls or generate a maze, then watch A* and Dijkstra search the grid.
- **AI Trainer** evolves sequences of swaps and charts how fitness changes over generations.

### Write your own sort

Open **Custom Code** to see the included Python example. Edit the `custom_sort` generator and choose **Run Custom Sort** to animate it. Each frame should yield `(array_state, colors, comparisons, swaps, accesses)`, with one color per array element and running totals for the counters. Use code you trust, since the editor executes Python locally.

![Custom Code tab showing the example Python sorting generator and its frame format](docs/screenshots/custom-code.png)

## Development

```bash
python run_tests.py
```

The test runner checks ascending and descending sorting, empty and single-item inputs, recording, and cumulative Merge Sort and Quick Sort metrics. GitHub Actions runs the suite on Windows and Linux with Python 3.13, both before and after installing the optional dependencies.

| File | Role |
| --- | --- |
| [main_app.py](main_app.py) | Desktop entry point |
| [ui_setup.py](ui_setup.py) and [visualizer.py](visualizer.py) | Controls, canvas, animation, and interaction |
| [sorting_algorithms.py](sorting_algorithms.py) | Sorting generators that yield animation frames |
| [algorithms_info.py](algorithms_info.py) | Algorithm descriptions, pseudocode, and complexity |
| [tests/](tests/) | Sorting and recorder tests |

## License

This project is released under the [MIT License](LICENSE).
