import sublime
import sublime_plugin
import json
import os

COLORS = {
    "yellow": "#FFF2A8",
    "green": "#B7F7C1",
    "blue": "#B8DEFF",
    "pink": "#FFC0CB",
    "purple": "#DCC6FF",
    "orange": "#FFD0A3"
}


def get_highlight_file(view=None):

    return os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "highlights.json"
    )


def get_document_key(view):

    file_name = view.file_name()

    if not file_name:
        return None

    return os.path.abspath(file_name)


def get_legacy_highlight_file(view):

    file_name = view.file_name()

    if not file_name:
        return None

    return file_name + ".highlights.json"


def read_highlight_store():

    highlight_file = get_highlight_file()

    if not os.path.exists(highlight_file):
        return {}

    try:

        with open(highlight_file, "r", encoding="utf-8") as file:
            store = json.load(file)

        if not isinstance(store, dict):
            raise ValueError("Invalid highlight storage format.")

        return store

    except (OSError, json.JSONDecodeError, ValueError) as error:

        sublime.status_message(f"Could not read highlight storage: {error}")

        return None


def write_highlight_store(store):

    highlight_file = get_highlight_file()

    try:

        with open(highlight_file, "w", encoding="utf-8") as file:
            json.dump(store, file, indent=4)

        return True

    except OSError as error:

        sublime.status_message(f"Could not save highlights: {error}")

        return False


def save_highlights(view):

    document_key = get_document_key(view)

    if not document_key:
        return False

    store = read_highlight_store()

    if store is None:
        return False

    highlights = []

    for color in COLORS:

        key = f"highlight_palette_{color}"

        for region in view.get_regions(key):

            highlights.append({
                "color": color,
                "start": region.begin(),
                "end": region.end()
            })

    store[document_key] = highlights

    return write_highlight_store(store)


def load_highlights(view):

    if not view.is_valid():
        return False

    if view.is_loading():
        return False

    document_key = get_document_key(view)

    if not document_key:
        return False

    store = read_highlight_store()

    if store is None:
        return False

    if document_key not in store:

        legacy_file = get_legacy_highlight_file(view)

        if legacy_file and os.path.exists(legacy_file):

            try:

                with open(legacy_file, "r", encoding="utf-8") as file:
                    legacy_highlights = json.load(file)

                if not isinstance(legacy_highlights, list):
                    raise ValueError("Invalid legacy highlight data.")

                store[document_key] = legacy_highlights

                if write_highlight_store(store):
                    os.remove(legacy_file)

            except (OSError, json.JSONDecodeError, ValueError) as error:

                sublime.status_message(
                    f"Could not migrate highlights: {error}"
                )

                return False

    highlights = store.get(document_key, [])

    if not isinstance(highlights, list):
        sublime.status_message("Invalid highlight data.")
        return False

    regions_by_color = {color: [] for color in COLORS}

    for highlight in highlights:

        if not isinstance(highlight, dict):
            continue

        color = highlight.get("color")
        start = highlight.get("start")
        end = highlight.get("end")

        if color not in COLORS:
            continue

        if type(start) is not int or type(end) is not int:
            continue

        if start < 0 or end <= start or end > view.size():
            continue

        regions_by_color[color].append(
            sublime.Region(start, end)
        )

    for color, regions in regions_by_color.items():

        view.add_regions(
            f"highlight_palette_{color}",
            regions,
            f"markup.highlight.{color}",
            "",
            sublime.DRAW_NO_OUTLINE
        )

    sublime.status_message("Highlights restored.")

    return True


def schedule_highlight_load(view, attempts=20):

    def attempt_load(remaining_attempts):

        if not view.is_valid():
            return

        if view.is_loading():

            if remaining_attempts > 0:
                sublime.set_timeout(
                    lambda: attempt_load(remaining_attempts - 1),
                    100
                )

            return

        load_highlights(view)

    sublime.set_timeout(
        lambda: attempt_load(attempts),
        100
    )


class HighlightPersistenceListener(sublime_plugin.EventListener):

    def on_init(self, views):

        for view in views:
            schedule_highlight_load(view)

    def on_load(self, view):

        schedule_highlight_load(view)

    def on_post_save(self, view):

        save_highlights(view)


class ShowHighlightPaletteCommand(sublime_plugin.TextCommand):

    def run(self, edit):

        selections = [
            sublime.Region(region.a, region.b)
            for region in self.view.sel()
            if not region.empty()
        ]

        if not selections:
            sublime.status_message("Select some text first.")
            return

        html = """
        <body>
            <h3>Choose Highlight Color</h3>
            <p>
                <a href="highlight://yellow">
                    <span style="color: #FFF2A8;">&#9632;</span> Yellow
                </a>
            </p>
            <p>
                <a href="highlight://green">
                    <span style="color: #B7F7C1;">&#9632;</span> Green
                </a>
            </p>
            <p>
                <a href="highlight://blue">
                    <span style="color: #B8DEFF;">&#9632;</span> Blue
                </a>
            </p>
            <p>
                <a href="highlight://pink">
                    <span style="color: #FFC0CB;">&#9632;</span> Pink
                </a>
            </p>
            <p>
                <a href="highlight://purple">
                    <span style="color: #DCC6FF;">&#9632;</span> Purple
                </a>
            </p>
            <p>
                <a href="highlight://orange">
                    <span style="color: #FFD0A3;">&#9632;</span> Orange
                </a>
            </p>
        </body>
        """

        def on_navigate(href):

            if not href.startswith("highlight://"):
                return

            color = href.replace("highlight://", "")

            if color not in COLORS:
                return

            key = f"highlight_palette_{color}"

            existing_regions = self.view.get_regions(key)

            self.view.add_regions(
                key,
                existing_regions + selections,
                f"markup.highlight.{color}",
                "",
                sublime.DRAW_NO_OUTLINE
            )

            save_highlights(self.view)

            self.view.hide_popup()

            sublime.status_message(f"Applied {color} highlight.")

        self.view.show_popup(
            html,
            max_width=300,
            max_height=350,
            on_navigate=on_navigate
        )


class RemoveTextHighlightCommand(sublime_plugin.TextCommand):

    def run(self, edit):

        selections = [
            sublime.Region(region.begin(), region.end())
            for region in self.view.sel()
            if not region.empty()
        ]

        if not selections:
            sublime.status_message("Select highlighted text first.")
            return

        for color in COLORS:

            key = f"highlight_palette_{color}"

            existing_regions = self.view.get_regions(key)

            remaining_regions = []

            for region in existing_regions:

                fragments = [region]

                for selection in selections:

                    updated_fragments = []

                    for fragment in fragments:

                        if not fragment.intersects(selection):
                            updated_fragments.append(fragment)
                            continue

                        if selection.begin() > fragment.begin():
                            updated_fragments.append(
                                sublime.Region(
                                    fragment.begin(),
                                    min(selection.begin(), fragment.end())
                                )
                            )

                        if selection.end() < fragment.end():
                            updated_fragments.append(
                                sublime.Region(
                                    max(selection.end(), fragment.begin()),
                                    fragment.end()
                                )
                            )

                    fragments = updated_fragments

                remaining_regions.extend(
                    fragment
                    for fragment in fragments
                    if not fragment.empty()
                )

            self.view.add_regions(
                key,
                remaining_regions,
                f"markup.highlight.{color}",
                "",
                sublime.DRAW_NO_OUTLINE
            )

        save_highlights(self.view)

        sublime.status_message("Selected highlight removed.")
