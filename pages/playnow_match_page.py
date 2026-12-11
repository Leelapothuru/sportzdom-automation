"""Reusable PlayNow match creation interactions for Running and Swimming."""

from dataclasses import dataclass
import random
from xml.etree import ElementTree

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


@dataclass(frozen=True)
class PlayNowSport:
    name: str
    category: str
    place_type: str
    distance_meters: str
    subcategories: tuple[str, ...]
    default_subcategory: str


PLAYNOW_SPORTS = {
    "running": PlayNowSport(
        name="Running",
        category="Athletics",
        place_type="VENUE",
        distance_meters="100",
        subcategories=("base run", "long distance run", "half marathon", "track event"),
        default_subcategory="base run",
    ),
    "swimming": PlayNowSport(
        name="Swimming",
        category="Water",
        place_type="POOL",
        distance_meters="50",
        subcategories=("breaststroke", "backstroke", "butterfly", "freestyle"),
        default_subcategory="freestyle",
    ),
}


class PlayNowMatchPage:
    HOME = (AppiumBy.ACCESSIBILITY_ID, "Home\nHome")
    PLAY = (AppiumBy.ACCESSIBILITY_ID, "Play\nPlay")
    START_MATCH = (AppiumBy.ACCESSIBILITY_ID, "Start a match")
    PLAY_NOW = (
        AppiumBy.ACCESSIBILITY_ID,
        "Play now\nStart the match and score it live right away",
    )
    CONTINUE_PLAY_NOW = (AppiumBy.ACCESSIBILITY_ID, "Continue to play now")
    YES_PLAYING = (AppiumBy.ACCESSIBILITY_ID, "Yes, I am playing")
    ORGANISING = (AppiumBy.ACCESSIBILITY_ID, "No, I am only organising")
    CREATE_MATCH = (AppiumBy.ACCESSIBILITY_ID, "Create match")
    EVENT_DISTANCE = (AppiumBy.CLASS_NAME, "android.widget.EditText")
    SEARCH_FIELD = (AppiumBy.CLASS_NAME, "android.widget.EditText")
    SCROLL_VIEW = (AppiumBy.CLASS_NAME, "android.widget.ScrollView")
    SHOW_IN_YOUR_SPORTS = (AppiumBy.ACCESSIBILITY_ID, "Show in Your sports")
    REMOVE_FROM_YOUR_SPORTS = (
        AppiumBy.ACCESSIBILITY_ID,
        "Remove from Your sports",
    )
    FOLLOW = (AppiumBy.ACCESSIBILITY_ID, "Follow")
    UNFOLLOW = (AppiumBy.ACCESSIBILITY_ID, "Unfollow")
    FULL_STATS = (AppiumBy.ACCESSIBILITY_ID, "Full stats")
    ADD_PLAYER = (AppiumBy.ACCESSIBILITY_ID, "Add Player")
    REMOVE_PLAYER = (AppiumBy.ACCESSIBILITY_ID, "Remove Player")
    REMOVE_PARTICIPANT = (AppiumBy.ACCESSIBILITY_ID, "Remove")
    DEFAULT_TIMEOUT = 20

    def __init__(self, driver, sport, timeout=DEFAULT_TIMEOUT):
        if sport not in PLAYNOW_SPORTS.values():
            raise ValueError(f"Unsupported PlayNow sport configuration: {sport!r}")
        self.driver = driver
        self.sport = sport
        self.wait = WebDriverWait(driver, timeout)

    def _click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def _wait_for_text(self, text):
        return self.wait.until(
            lambda driver: driver.page_source
            if text.casefold() in driver.page_source.casefold()
            else False
        )

    def _wait_for_source_change(self, source):
        return self.wait.until(
            lambda driver: (
                driver.page_source if driver.page_source != source else False
            )
        )

    @staticmethod
    def _tree(source, description):
        try:
            return ElementTree.fromstring(source)
        except ElementTree.ParseError as error:
            raise AssertionError(f"Appium returned an invalid {description} hierarchy") from error

    @staticmethod
    def _visible_labels(source):
        root = PlayNowMatchPage._tree(source, "PlayNow")
        return [
            (node.attrib.get("content-desc") or node.attrib.get("text") or "").strip()
            for node in root.iter()
            if node.attrib.get("displayed", "true").lower() == "true"
            and (node.attrib.get("content-desc") or node.attrib.get("text") or "").strip()
        ]

    def _is_home(self, source=None):
        source = source if source is not None else self.driver.page_source
        labels = "\n".join(self._visible_labels(source)).casefold()
        return all(
            marker.casefold() in labels
            for marker in ("Upcoming", "Completed", "Home\nHome")
        )

    def go_to_home(self, max_steps=12):
        """Return to Home, discarding only an unsubmitted match draft if prompted."""
        for _ in range(max_steps):
            source = self.driver.page_source
            if self._is_home(source):
                return

            if "Match Confirmation" in source:
                self._click((AppiumBy.ACCESSIBILITY_ID, "Back"))
                self.wait.until(lambda driver: self._is_home(driver.page_source))
                return

            if "Discard this match?" in source:
                self._click((AppiumBy.ACCESSIBILITY_ID, "Discard"))
                self._wait_for_source_change(source)
                continue

            if "PLAYER STATS" in source or "Choose the scorer" in source or "Choose the officials" in source:
                close_buttons = self.driver.find_elements(
                    AppiumBy.ACCESSIBILITY_ID, "Close"
                )
                if close_buttons and close_buttons[0].is_displayed():
                    close_buttons[0].click()
                    self._wait_for_source_change(source)
                    continue

            home_buttons = self.driver.find_elements(*self.HOME)
            if home_buttons and any(button.is_displayed() for button in home_buttons):
                home_buttons[0].click()
                self.wait.until(lambda driver: self._is_home(driver.page_source))
                return

            self.driver.back()
            self._wait_for_source_change(source)

        raise TimeoutException(
            f"Could not return to Home after {max_steps} navigation steps"
        )

    def open_play(self):
        self.go_to_home()
        self._click(self.PLAY)
        self._wait_for_text("All sports")

    def select_sport_from_play(self, sport=None):
        sport = sport or self.sport
        category = (AppiumBy.ACCESSIBILITY_ID, sport.category)
        self._click(category)
        self.wait.until(
            lambda driver: (
                driver.find_element(*category).get_attribute("selected") or ""
            ).casefold()
            == "true"
        )
        self._click((AppiumBy.ACCESSIBILITY_ID, sport.name))
        self._wait_for_text(sport.name)
        self._wait_for_text("Start a match")

    def verify_sport_categories(self):
        for category_name in ("Athletics", "Water"):
            locator = (AppiumBy.ACCESSIBILITY_ID, category_name)
            self._click(locator)
            self.wait.until(
                lambda driver: (
                    driver.find_element(*locator).get_attribute("selected") or ""
                ).casefold()
                == "true"
            )
        self._click((AppiumBy.ACCESSIBILITY_ID, self.sport.category))
        self.wait.until(
            lambda driver: (
                driver.find_element(
                    AppiumBy.ACCESSIBILITY_ID, self.sport.category
                ).get_attribute("selected") or ""
            ).casefold()
            == "true"
        )

    def _sports_membership_control(self, required=True):
        for label in ("Show in Your sports", "Remove from Your sports"):
            elements = self.driver.find_elements(
                AppiumBy.ACCESSIBILITY_ID, label
            )
            for element in elements:
                if element.is_displayed() and element.is_enabled():
                    return label, element
        if required:
            raise AssertionError(
                "The sport details sheet did not expose a Show in Your sports toggle"
            )
        return None

    def _sports_membership_state(self, required=True):
        control = self._sports_membership_control(required=required)
        if control is None:
            return None
        label, element = control
        if label == "Remove from Your sports":
            return True
        checked = (element.get_attribute("checked") or "").casefold()
        if checked in ("true", "false"):
            return checked == "true"
        selected = (element.get_attribute("selected") or "").casefold()
        if selected in ("true", "false"):
            return selected == "true"
        return False

    def _sports_membership_state_changed(self, before):
        state = self._sports_membership_state(required=False)
        return state is not None and state != before

    def toggle_sport_membership(self):
        before = self._sports_membership_state()
        label, element = self._sports_membership_control()
        element.click()
        self.wait.until(
            lambda driver: self._sports_membership_state_changed(before),
            message="Sport membership toggle did not change state",
        )
        after = self._sports_membership_state()
        if before == after:
            raise AssertionError("Sport membership toggle did not change state")
        return after

    def verify_sport_membership_toggle(self):
        initial = self._sports_membership_state()
        toggled = self.toggle_sport_membership()
        restored = self.toggle_sport_membership()
        if toggled == initial or restored != initial:
            raise AssertionError(
                "Show in Your sports did not switch ON and OFF and restore its "
                "original state"
            )

    def open_sport(self):
        self.open_play()
        self.select_sport_from_play()

    def return_to_play(self):
        before = self.driver.page_source
        self.driver.back()
        self._wait_for_source_change(before)
        self._wait_for_text("All sports")

    def open_shop_and_return(self):
        before = self.driver.page_source
        self._click((AppiumBy.ACCESSIBILITY_ID, "Shop"))
        shop_source = self._wait_for_source_change(before)
        if not any("shop" in label.casefold() for label in self._visible_labels(shop_source)):
            raise AssertionError("Shop action did not navigate to a Shop screen")
        self.driver.back()
        self._return_to_sport_detail()

    def open_rules_and_wiki_and_return(self):
        before = self.driver.page_source
        self._click((AppiumBy.ACCESSIBILITY_ID, "Rules & wiki"))
        route_source = self._wait_for_source_change(before)
        available_actions = []
        for page_name in ("Rules", "Wiki"):
            buttons = [
                button
                for button in self.driver.find_elements(
                    AppiumBy.ACCESSIBILITY_ID, page_name
                )
                if button.is_displayed() and button.is_enabled()
            ]
            if buttons:
                available_actions.append((page_name, buttons[0]))

        if not available_actions:
            route_labels = self._visible_labels(route_source)
            if not any(
                topic in label.casefold()
                for label in route_labels
                for topic in ("rules", "wiki")
            ):
                raise AssertionError(
                    "Rules & wiki did not show a Rules or Wiki destination"
                )
        else:
            for page_name, button in available_actions:
                current_source = self.driver.page_source
                button.click()
                destination = self._wait_for_source_change(current_source)
                if not any(
                    page_name.casefold() in label.casefold()
                    for label in self._visible_labels(destination)
                ):
                    raise AssertionError(
                        f"The {page_name} action did not show its destination"
                    )
                self.driver.back()
                self._wait_for_source_change(destination)

        route_source = self.driver.page_source
        if "Start a match" not in route_source:
            self._click((AppiumBy.ACCESSIBILITY_ID, "Back"))
            self._wait_for_source_change(route_source)
        self._return_to_sport_detail()

    def _return_to_sport_detail(self):
        source = self.wait.until(
            lambda driver: (
                driver.page_source
                if "Start a match" in driver.page_source
                or "All sports" in driver.page_source
                else False
            )
        )
        if "Start a match" not in source:
            self.select_sport_from_play()

    def open_participation_screen(self):
        self._click(self.START_MATCH)
        return self._wait_for_text("Select Whom To Play")

    def continue_with_play_now(self, playing=True):
        self.select_play_now()
        self.continue_to_player_mode()
        self.select_player_mode(playing)
        self._wait_for_text(f"Play - {self.sport.name}")
        self._wait_for_text("New match")

    def select_play_now(self):
        self._click(self.PLAY_NOW)

    def continue_to_player_mode(self):
        self._click(self.CONTINUE_PLAY_NOW)
        self._wait_for_text("Are you playing in this event?")

    def select_player_mode(self, playing=True):
        self._click(self.YES_PLAYING if playing else self.ORGANISING)
        self._wait_for_text(f"Play - {self.sport.name}")
        self._wait_for_text("New match")

    def is_continue_enabled(self):
        button = self.wait.until(
            EC.presence_of_element_located(
                (AppiumBy.ACCESSIBILITY_ID, "Choose when to play")
            )
        )
        return button.is_enabled()

    def button_enabled(self, label):
        button = self.wait.until(
            EC.presence_of_element_located(
                (AppiumBy.ACCESSIBILITY_ID, label)
            )
        )
        return button.is_enabled()

    def click_button(self, label):
        self._click((AppiumBy.ACCESSIBILITY_ID, label))

    def play_now_continue_enabled(self):
        return self.button_enabled("Continue to play now")

    def create_button_enabled(self):
        button = self.wait.until(
            EC.presence_of_element_located(self.CREATE_MATCH)
        )
        return button.is_enabled()

    def select_subcategory(self, subcategory):
        if subcategory not in self.sport.subcategories:
            raise ValueError(
                f"Unsupported {self.sport.name} subcategory {subcategory!r}; "
                f"choose one of {self.sport.subcategories}"
            )
        locator = (AppiumBy.ACCESSIBILITY_ID, subcategory)
        for scroll_count in range(13):
            options = self.driver.find_elements(*locator)
            if any(
                option.is_displayed() and option.is_enabled()
                for option in options
            ):
                self._click(locator)
                return
            if scroll_count == 12:
                break
            if not self._scroll("down"):
                options = self.driver.find_elements(*locator)
                if any(
                    option.is_displayed() and option.is_enabled()
                    for option in options
                ):
                    self._click(locator)
                    return
                break
        raise AssertionError(
            f"The {self.sport.name} subcategory {subcategory!r} was not visible"
        )

    def _visible_event_distance_field(self):
        fields = self.driver.find_elements(*self.EVENT_DISTANCE)
        if len(fields) > 1:
            raise AssertionError(
                f"Expected one event-distance field, found {len(fields)}"
            )
        if fields and fields[0].is_displayed() and fields[0].is_enabled():
            return fields[0]
        return None

    def _scroll_to_event_distance(self):
        for scroll_count in range(13):
            field = self._visible_event_distance_field()
            if field is not None:
                return field
            if scroll_count == 12:
                break
            can_scroll_more = self._scroll("down")
            if not can_scroll_more:
                field = self._visible_event_distance_field()
                if field is not None:
                    return field
                break
        raise AssertionError(
            "The event-distance field was not visible in the match form"
        )

    def enter_event_distance(self, distance):
        field = self._scroll_to_event_distance()
        field.click()
        field.clear()
        if distance:
            field.send_keys(str(distance))
        if self.driver.is_keyboard_shown():
            self.driver.hide_keyboard()
        self.wait.until(
            lambda driver: (
                driver.find_element(*self.EVENT_DISTANCE).get_attribute("text") or ""
            )
            == str(distance)
        )

    def event_distance(self):
        fields = self.driver.find_elements(*self.EVENT_DISTANCE)
        if len(fields) != 1:
            return ""
        return fields[0].get_attribute("text") or ""

    def _scroll(self, direction):
        areas = self.driver.find_elements(*self.SCROLL_VIEW)
        if not areas:
            raise AssertionError("PlayNow ScrollView was not found")
        return self.driver.execute_script(
            "mobile: scrollGesture",
            {
                "elementId": areas[0].id,
                "direction": direction,
                "percent": 0.7,
            },
        )

    def _place_card_label(self):
        root = self._tree(self.driver.page_source, "PlayNow")
        marker = f"\nWhere\n{self.sport.place_type}\n"
        return next(
            (
                node.attrib.get("content-desc", "")
                for node in root.iter()
                if marker in node.attrib.get("content-desc", "")
                and node.attrib.get("displayed", "true").lower() == "true"
            ),
            "",
        )

    def _scroll_to_place_card(self):
        for _ in range(12):
            label = self._place_card_label()
            if label:
                return label
            if not self._scroll("down"):
                break
        raise AssertionError(
            f"The {self.sport.place_type.lower()} section was not visible in "
            "the match form"
        )

    def select_first_place(self):
        place_card = self._scroll_to_place_card()
        self._click((AppiumBy.ACCESSIBILITY_ID, place_card))
        picker_heading = f"Choose a {self.sport.place_type.lower()}"
        self._wait_for_text(picker_heading)

        for _ in range(12):
            root = self._tree(self.driver.page_source, "place picker")
            choices = [
                node.attrib.get("content-desc", "").strip()
                for node in root.iter()
                if node.attrib.get("clickable", "false").lower() == "true"
                and node.attrib.get("enabled", "true").lower() == "true"
                and node.attrib.get("displayed", "true").lower() == "true"
                and node.attrib.get("content-desc", "").count("\n") >= 2
                and not node.attrib.get("content-desc", "").casefold().startswith(
                    ("scrim", "choose a ", "in ", "other ")
                )
                and "not listed" not in node.attrib.get("content-desc", "").casefold()
            ]
            if choices:
                selected_label = choices[0]
                selected_name = selected_label.splitlines()[0].strip()
                self._click((AppiumBy.ACCESSIBILITY_ID, selected_label))
                self._wait_for_text(f"\n{self.sport.place_type}\n{selected_name}")
                return selected_name
            if not self._scroll("down"):
                break

        raise AssertionError(
            f"No selectable {self.sport.place_type.lower()} was exposed by the picker"
        )

    @staticmethod
    def _place_candidates(source):
        root = PlayNowMatchPage._tree(source, "place picker")
        candidates = []
        seen_labels = set()
        for node in root.iter():
            label = node.attrib.get("content-desc", "").strip()
            normalized = label.casefold()
            if (
                node.attrib.get("clickable", "false").lower() != "true"
                or node.attrib.get("enabled", "true").lower() != "true"
                or node.attrib.get("displayed", "true").lower() != "true"
                or label.count("\n") < 2
                or normalized.startswith(("scrim", "choose a ", "in ", "other "))
                or "not listed" in normalized
                or label in seen_labels
            ):
                continue
            name = label.splitlines()[0].strip()
            if name:
                candidates.append((name, label))
                seen_labels.add(label)
        return candidates

    def search_place_and_select(self, invalid_query="__no_such_place__"):
        place_card = self._scroll_to_place_card()
        self._click((AppiumBy.ACCESSIBILITY_ID, place_card))
        search_field = self.wait.until(
            lambda driver: self._search_field_with_search_hint(),
            message=(
                f"The {self.sport.place_type.lower()} picker did not expose "
                "a search field"
            ),
        )

        candidates = self._place_candidates(self.driver.page_source)
        if not candidates:
            for _ in range(12):
                if not self._scroll("down"):
                    break
                candidates = self._place_candidates(self.driver.page_source)
                if candidates:
                    break
        top_three = candidates[:3]
        if not top_three:
            raise AssertionError(
                f"No selectable {self.sport.place_type.lower()} results were displayed"
            )

        self.enter_search_query(
            invalid_query,
            require_search_hint=True,
            search_field=search_field,
        )
        self.wait.until(
            lambda driver: not self._place_candidates(driver.page_source)
        )

        requested_name = top_three[0][0]
        self.enter_search_query(
            requested_name,
            require_search_hint=True,
            search_field=search_field,
        )
        self.wait.until(
            lambda driver: any(
                name.casefold() == requested_name.casefold()
                for name, _ in self._place_candidates(driver.page_source)
            )
        )
        matching = next(
            (
                (name, label)
                for name, label in self._place_candidates(self.driver.page_source)[:3]
                if name.casefold() == requested_name.casefold()
            ),
            None,
        )
        if matching is None:
            raise AssertionError(
                f"Searching {requested_name!r} did not return it in the top three"
            )
        selected_name, selected_label = matching
        self._click((AppiumBy.ACCESSIBILITY_ID, selected_label))
        self.wait.until(
            lambda driver: selected_name.casefold()
            in self._place_card_label().casefold(),
            message=(
                f"Selected {self.sport.place_type.lower()} "
                f"{selected_name!r} did not appear on the match form"
            ),
        )
        self._dismiss_keyboard_if_shown()
        return selected_name

    @staticmethod
    def _participant_names(source):
        root = PlayNowMatchPage._tree(source, "participant")
        for node in root.iter():
            lines = [
                line.strip()
                for line in node.attrib.get("content-desc", "").splitlines()
                if line.strip()
            ]
            if "Participants" not in lines:
                continue
            start = lines.index("Participants") + 1
            if start < len(lines) and lines[start].isdigit():
                start += 1
            names = []
            index = start
            while index + 1 < len(lines):
                if lines[index].isdigit():
                    names.append(lines[index + 1])
                    index += 2
                else:
                    index += 1
            return names
        return []

    @staticmethod
    def _removable_participant_names(participant_names, remove_button_count):
        if remove_button_count > len(participant_names):
            raise AssertionError(
                f"Found {remove_button_count} remove controls for "
                f"{len(participant_names)} participants"
            )
        return participant_names[len(participant_names) - remove_button_count :]

    @staticmethod
    def _picker_candidates(source):
        root = PlayNowMatchPage._tree(source, "participant picker")
        candidates = []
        seen_names = set()
        for node in root.iter():
            label = node.attrib.get("content-desc", "").strip()
            lines = [line.strip() for line in label.splitlines() if line.strip()]
            if (
                node.attrib.get("clickable", "false").lower() == "true"
                and node.attrib.get("enabled", "true").lower() == "true"
                and len(lines) >= 4
                and lines[0] not in ("PLAYER STATS", "Scrim")
                and "PARTICIPANTS" not in label.upper()
            ):
                name = lines[1]
                if name not in seen_names:
                    candidates.append((name, label))
                    seen_names.add(name)
        return candidates

    def _visible_search_fields(self):
        fields = [
            field
            for field in self.driver.find_elements(*self.SEARCH_FIELD)
            if field.is_displayed() and field.is_enabled()
        ]
        return fields

    def _search_field_with_search_hint(self):
        return next(
            (
                field
                for field in self._visible_search_fields()
                if "search" in (field.get_attribute("hint") or "").casefold()
            ),
            None,
        )

    def _search_field(self, require_search_hint=False):
        fields = self._visible_search_fields()
        search_fields = [
            field
            for field in fields
            if "search" in (field.get_attribute("hint") or "").casefold()
        ]
        if search_fields:
            return search_fields[0]
        if not require_search_hint and len(fields) == 1:
            return fields[0]
        if require_search_hint:
            raise AssertionError(
                "No visible search field with a search hint was found"
            )
        raise AssertionError(
            f"Expected one visible search field, found {len(fields)}"
        )

    def enter_search_query(
        self, query, require_search_hint=False, search_field=None
    ):
        field = (
            search_field
            if search_field is not None
            else self._search_field(require_search_hint=require_search_hint)
        )
        field.click()
        field.clear()
        field.send_keys(query)
        if not require_search_hint and self.driver.is_keyboard_shown():
            self.driver.hide_keyboard()
        self.wait.until(
            lambda driver: query.casefold()
            in (field.get_attribute("text") or "").casefold(),
            message=f"Search field did not contain query {query!r}",
        )
        return self.driver.page_source

    def verify_player_search(self, prefix, invalid_query="__no_such_player__"):
        self.enter_search_query(invalid_query)
        self.wait.until(
            lambda driver: not self._picker_candidates(driver.page_source)
        )
        self.enter_search_query(prefix)
        candidates = [
            (name, label)
            for name, label in self._picker_candidates(self.driver.page_source)
            if name.casefold().startswith(prefix.casefold())
        ]
        if not candidates:
            raise AssertionError(
                f"No selectable player names start with prefix {prefix!r}"
            )
        return candidates

    def _open_participant_picker(self):
        source = self.driver.page_source
        if "1000 PARTICIPANTS" in source:
            return
        labels = self._visible_labels(source)
        action = next(
            (
                label
                for label in (
                    "Add or change participants",
                    "Select participants",
                    "Add participants",
                )
                if any(label.casefold() == item.casefold() for item in labels)
            ),
            None,
        )
        if action is None:
            raise AssertionError("The Create Match page has no participant action")
        self._click((AppiumBy.ACCESSIBILITY_ID, action))
        self._wait_for_text("1000 PARTICIPANTS")

    def _select_player_card(self, label):
        self._click((AppiumBy.ACCESSIBILITY_ID, label))
        self._wait_for_text("PLAYER STATS")

    def _return_to_player_stats(self, source):
        back_buttons = self.driver.find_elements(AppiumBy.ACCESSIBILITY_ID, "Back")
        if back_buttons and back_buttons[0].is_displayed():
            back_buttons[0].click()
        else:
            self.driver.back()
        self._wait_for_source_change(source)
        self._wait_for_text("PLAYER STATS")

    def _visit_player_stats_page(self, label, page_name):
        before = self.driver.page_source
        self._click((AppiumBy.ACCESSIBILITY_ID, label))
        destination = self._wait_for_source_change(before)
        if destination == before:
            raise AssertionError(f"Could not navigate to {page_name}")
        self._return_to_player_stats(destination)

    def review_player_profile(self):
        """Exercise follow state, Full stats, and Matches for the open player sheet."""
        self._wait_for_text("PLAYER STATS")
        follow_buttons = self.driver.find_elements(*self.FOLLOW)
        unfollow_buttons = self.driver.find_elements(*self.UNFOLLOW)
        if not any(button.is_displayed() for button in follow_buttons + unfollow_buttons):
            raise AssertionError("Player Stats exposes neither Follow nor Unfollow")
        is_following = not any(
            button.is_displayed() for button in follow_buttons
        )
        if is_following:
            self._click(self.UNFOLLOW)
            self.wait.until(
                lambda driver: any(
                    button.is_displayed()
                    for button in driver.find_elements(*self.FOLLOW)
                )
            )
            self._click(self.FOLLOW)
            self.wait.until(
                lambda driver: any(
                    button.is_displayed()
                    for button in driver.find_elements(*self.UNFOLLOW)
                )
            )
        else:
            if not any(button.is_displayed() for button in follow_buttons):
                raise AssertionError("Player Stats exposes neither Follow nor Unfollow")
            self._click(self.FOLLOW)
            self.wait.until(
                lambda driver: any(
                    button.is_displayed()
                    for button in driver.find_elements(*self.UNFOLLOW)
                )
            )
            self._click(self.UNFOLLOW)
            self.wait.until(
                lambda driver: any(
                    button.is_displayed()
                    for button in driver.find_elements(*self.FOLLOW)
                )
            )

        self._visit_player_stats_page("Full stats", "Full stats")
        matches_label = next(
            (
                label
                for label in ("My Matches", "Matches")
                if self.driver.find_elements(AppiumBy.ACCESSIBILITY_ID, label)
            ),
            None,
        )
        if matches_label is None:
            raise AssertionError("Player Stats did not expose a Matches action")
        self._visit_player_stats_page(matches_label, matches_label)

    def review_selected_player_profiles(self, participant_names):
        for participant_name in participant_names:
            self.enter_search_query(participant_name)
            candidate = next(
                (
                    label
                    for name, label in self._picker_candidates(self.driver.page_source)
                    if name.casefold() == participant_name.casefold()
                ),
                None,
            )
            if candidate is None:
                raise AssertionError(
                    f"Selected participant {participant_name!r} was not searchable"
                )
            self._select_player_card(candidate)
            self.review_player_profile()
            source = self.driver.page_source
            self.driver.back()
            self._wait_for_source_change(source)
            self._wait_for_text("1000 PARTICIPANTS")

    def _remove_player_from_sheet(self, label):
        self._select_player_card(label)
        remove_buttons = [
            button
            for button in self.driver.find_elements(*self.REMOVE_PLAYER)
            if button.is_displayed() and button.is_enabled()
        ]
        if not remove_buttons:
            raise AssertionError(
                "The selected player's stats sheet did not expose Remove Player"
            )
        before = self.driver.page_source
        remove_buttons[0].click()
        self._wait_for_source_change(before)
        self.wait.until(
            lambda driver: "PLAYER STATS" not in driver.page_source
        )

    def add_players_to_total(
        self,
        total,
        prefix,
        picker_open=False,
        initial_names=None,
        verify_search=True,
    ):
        if total < 1:
            raise ValueError("total must be at least one")
        selected_names = set(initial_names or ())
        if not picker_open:
            selected_names.update(
                self._participant_names(self.driver.page_source)
            )
            self._open_participant_picker()

        if verify_search:
            self.verify_player_search(prefix)
        first_profile_reviewed = False
        while len(selected_names) < total:
            candidates = [
                (name, label)
                for name, label in self._picker_candidates(self.driver.page_source)
                if name.casefold().startswith(prefix.casefold())
                and name not in selected_names
            ]
            if not candidates:
                if not self._scroll("down"):
                    raise AssertionError(
                        f"Only {len(selected_names)} players matched prefix "
                        f"{prefix!r}; required {total}"
                    )
                continue

            name, label = candidates[0]
            self._select_player_card(label)
            review_first_candidate = not first_profile_reviewed
            if review_first_candidate:
                self.review_player_profile()
                first_profile_reviewed = True
            self._click(self.ADD_PLAYER)
            self.wait.until(
                lambda driver: "PLAYER STATS" not in driver.page_source
            )
            selected_names.add(name)

            if review_first_candidate:
                self._remove_player_from_sheet(label)
                selected_names.remove(name)
                self._select_player_card(label)
                self._click(self.ADD_PLAYER)
                self.wait.until(
                    lambda driver: "PLAYER STATS" not in driver.page_source
                )
                selected_names.add(name)

        if len(selected_names) != total:
            raise AssertionError(
                f"Expected {total} total participants, found {len(selected_names)}"
            )
        return sorted(selected_names)

    def add_participants(self, additional_count):
        if additional_count < 1:
            raise ValueError("additional_count must be at least one")

        source = self.driver.page_source
        existing_names = set(self._participant_names(source))
        action = (
            "Add or change participants"
            if "Add or change participants" in source
            else "Select participants"
        )
        self._click((AppiumBy.ACCESSIBILITY_ID, action))
        self._wait_for_text("1000 PARTICIPANTS")

        added_names = []
        for _ in range(additional_count):
            candidates = self._picker_candidates(self.driver.page_source)
            candidate = next(
                (
                    (name, label)
                    for name, label in candidates
                    if name not in existing_names
                ),
                None,
            )
            if candidate is None:
                raise AssertionError(
                    "No unselected participant is visible in the participant picker"
                )
            name, label = candidate
            self._click((AppiumBy.ACCESSIBILITY_ID, label))
            self._wait_for_text("PLAYER STATS")
            self._click((AppiumBy.ACCESSIBILITY_ID, "Add Player"))
            self.wait.until(
                lambda driver: "PLAYER STATS" not in driver.page_source
            )
            existing_names.add(name)
            added_names.append(name)

        self.driver.back()
        self._wait_for_text(f"Play - {self.sport.name}")
        retained = set(self._participant_names(self.driver.page_source))
        if not set(added_names).issubset(retained):
            raise AssertionError(
                f"Participant selection was not retained: added={added_names}, "
                f"visible={sorted(retained)}"
            )
        return added_names

    def open_participant_picker(self):
        self._open_participant_picker()

    def remove_random_participant(self, seed=0):
        source = self.driver.page_source
        participant_names = self._participant_names(source)
        remove_buttons = [
            button
            for button in self.driver.find_elements(*self.REMOVE_PARTICIPANT)
            if button.is_displayed() and button.is_enabled()
        ]
        removable_names = self._removable_participant_names(
            participant_names, len(remove_buttons)
        )
        removable_count = len(remove_buttons)
        if removable_count == 0:
            raise AssertionError(
                "No selected participant with a visible remove control was found"
            )

        index = random.Random(seed).randrange(removable_count)
        removed_name = removable_names[index]
        remove_buttons[index].click()
        self.wait.until(
            lambda driver: removed_name
            not in self._participant_names(driver.page_source)
        )
        remaining = self._participant_names(self.driver.page_source)
        if len(remaining) != len(participant_names) - 1:
            raise AssertionError(
                f"Expected one participant removal, before={participant_names}, "
                f"after={remaining}"
            )
        return removed_name

    def open_new_place_form_and_return(self):
        self._scroll_to_place_card()
        button_name = (
            "New pool" if self.sport.place_type == "POOL" else "New venue"
        )
        self._click((AppiumBy.ACCESSIBILITY_ID, button_name))
        self._wait_for_text("Grounds Registration")
        before = self.driver.page_source
        self.driver.back()
        self._wait_for_source_change(before)
        self._wait_for_text(f"Play - {self.sport.name}")
        self._dismiss_keyboard_if_shown()

    def open_scorer_picker(self):
        self._click((AppiumBy.ACCESSIBILITY_ID, "Select scorer"))
        self._wait_for_text("Choose the scorer")

    def open_official_picker(self, role):
        if role not in ("referee", "judge"):
            raise ValueError("role must be 'referee' or 'judge'")
        self._scroll_to_button(f"Add {role}")
        self._click((AppiumBy.ACCESSIBILITY_ID, f"Add {role}"))
        self._wait_for_text("Choose the officials")

    def close_official_picker(self):
        self._click((AppiumBy.ACCESSIBILITY_ID, "Close"))
        self._wait_for_text("Match Confirmation")

    def _select_official(self, role, participant_name):
        if role == "scorer":
            confirm_button = "Set as scorer"
        else:
            confirm_button = f"Set 1 {role}"

        if role == "scorer":
            self.open_scorer_picker()
        else:
            self.open_official_picker(role)

        root = self._tree(self.driver.page_source, "official picker")
        matching = next(
            (
                node.attrib.get("content-desc", "").strip()
                for node in root.iter()
                if participant_name.casefold()
                in node.attrib.get("content-desc", "").casefold()
                and node.attrib.get("clickable", "false").lower() == "true"
                and node.attrib.get("enabled", "true").lower() == "true"
            ),
            None,
        )
        if matching is None:
            raise AssertionError(
                f"Participant {participant_name!r} is not selectable as {role}"
            )
        self._click((AppiumBy.ACCESSIBILITY_ID, matching))
        self._click((AppiumBy.ACCESSIBILITY_ID, confirm_button))
        self._wait_for_text("Match Confirmation")
        WebDriverWait(self.driver, 3).until(
            lambda driver: any(
                participant_name.casefold() in label.casefold()
                and role.casefold() in label.casefold()
                for label in self._visible_labels(driver.page_source)
            ),
            message=f"{participant_name!r} was not shown as {role} within 3 seconds",
        )
        self._wait_for_official_snackbar_to_dismiss(role)

    def _dismiss_keyboard_if_shown(self):
        if not self.driver.is_keyboard_shown():
            return
        self.driver.hide_keyboard()
        self.wait.until(
            lambda driver: not driver.is_keyboard_shown(),
            message="Keyboard remained visible after selecting a place",
        )

    def _visible_official_snackbar(self, role):
        locator = (AppiumBy.ACCESSIBILITY_ID, f"{role.title()} set.")
        return next(
            (
                element
                for element in self.driver.find_elements(*locator)
                if element.is_displayed()
            ),
            None,
        )

    def _drag_snackbar_down(self, snackbar):
        bounds = snackbar.rect
        screen_height = self.driver.get_window_size()["height"]
        x = bounds["x"] + bounds["width"] // 2
        start_y = bounds["y"] + bounds["height"] // 2
        end_y = min(screen_height - 1, start_y + max(40, bounds["height"] // 2))
        if end_y <= start_y:
            raise AssertionError("Not enough space to drag the snackbar down")
        self.driver.swipe(x, start_y, x, end_y, 500)

    def _wait_for_official_snackbar_to_dismiss(self, role):
        try:
            WebDriverWait(self.driver, 1).until(
                lambda driver: self._visible_official_snackbar(role),
                message=f"{role.title()} snackbar did not appear",
            )
        except TimeoutException:
            return

        try:
            WebDriverWait(self.driver, 5).until(
                lambda driver: self._visible_official_snackbar(role) is None,
                message=f"{role.title()} snackbar did not close within 5 seconds",
            )
        except TimeoutException:
            snackbar = self._visible_official_snackbar(role)
            if snackbar is None:
                return
            self._drag_snackbar_down(snackbar)
            WebDriverWait(self.driver, 2).until(
                lambda driver: self._visible_official_snackbar(role) is None,
                message=f"{role.title()} snackbar remained visible after dismissal",
            )

    def _scroll_to_button(self, label, max_gestures=12):
        locator = (AppiumBy.ACCESSIBILITY_ID, label)
        for _ in range(max_gestures):
            visible = [
                element
                for element in self.driver.find_elements(*locator)
                if element.is_displayed() and element.is_enabled()
            ]
            if visible:
                return
            if not self._scroll("down"):
                break
        raise AssertionError(f"Button {label!r} was not visible on the current screen")

    def assign_scorer(self, participant_name):
        self._select_official("scorer", participant_name)

    def assign_referee(self, participant_name):
        self._select_official("referee", participant_name)

    def assign_judge(self, participant_name):
        self._select_official("judge", participant_name)

    def _is_live_score_page(self, source):
        root = self._tree(source, "live match")
        labels = []
        score_selected = False
        for node in root.iter():
            if node.attrib.get("displayed", "true").casefold() == "true":
                label = (
                    node.attrib.get("content-desc")
                    or node.attrib.get("text")
                    or ""
                ).strip()
                if label:
                    labels.append(label.casefold())
            if node.attrib.get("selected", "").casefold() == "true":
                description_lines = (
                    node.attrib.get("content-desc") or ""
                ).splitlines()
                if (
                    description_lines
                    and description_lines[0].strip().casefold() == "score"
                ):
                    score_selected = True
                    break
        return (
            self.sport.name.casefold() in labels
            and "live" in labels
            and score_selected
        )

    def start_playing(self):
        self._scroll_to_button("Start playing")
        self._click((AppiumBy.ACCESSIBILITY_ID, "Start playing"))

        def live_score_page_source(driver):
            source = driver.page_source
            return source if self._is_live_score_page(source) else False

        return self.wait.until(
            live_score_page_source,
            message=(
                f"The {self.sport.name} live Score page did not appear "
                "after starting the match"
            ),
        )
