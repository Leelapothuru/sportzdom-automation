"""Page object for updating a user's sport positions from the profile drawer."""

import xml.etree.ElementTree as ElementTree
from dataclasses import dataclass

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.logout_page import LogoutPage


@dataclass(frozen=True)
class SportPositionCard:
    """A registered sport and its current position, if it has one."""

    sport: str
    accessibility_label: str
    current_position: str | None
    action: str


class MySportPositionsPage:
    """Interactions for the My Sport Positions page and its position picker."""

    PROFILE_ICON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.ImageView").instance(0)',
    )
    MY_SPORT_POSITIONS = (AppiumBy.ACCESSIBILITY_ID, "My Sport Positions")
    BACK_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.Button").instance(0)',
    )
    ADD_POSITION = (AppiumBy.ACCESSIBILITY_ID, "Add Position")
    UPDATE_POSITION = (AppiumBy.ACCESSIBILITY_ID, "Update Position")
    CHOOSE_STYLE = (AppiumBy.ACCESSIBILITY_ID, "Choose Style")
    UPDATE_PLAYING_STYLE = (AppiumBy.ACCESSIBILITY_ID, "Update Playing Style")

    # Only sports and positions supplied for this flow are included. An empty
    # tuple means the sport is listed but has no positions configured.
    SPORT_POSITIONS = {
        "basketball": ("Point guard", "Shooting guard", "Small forward", "Power forward", "Center"),
        "football": ("Goalkeeper", "Defender", "Midfielder", "Forward"),
        "handball": ("Goalkeeper", "Defender", "Wing", "Pivot", "Playmaker"),
        "kabaddi": ("Raider", "Defender", "All-rounder"),
        "cricket": ("Batsman", "Bowler", "Wicketkeeper", "All-rounder"),
        "volleyball": ("Setter", "Outside hitter", "Middle blocker", "Opposite hitter", "Libero"),
        "throwball": (),
        "sepak takraw": ("Tekong", "Feeder", "Striker"),
        "kho kho": ("Chaser", "Runner"),
        "hockey": ("Goalkeeper", "Defender", "Midfielder", "Forward"),
        "rugby": ("Prop", "Hooker", "Lock", "Flanker", "Number eight", "Scrum-half", "Fly-half", "Wing", "Center", "Fullback"),
    }

    def __init__(self, driver, timeout=20):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)
        self.home = LogoutPage(driver, timeout)

    @staticmethod
    def _label(node):
        return (node.get("content-desc") or node.get("text") or "").strip()

    @classmethod
    def parse_sport_cards(cls, page_source):
        """Read sport cards in screen order from their Add/Update buttons."""
        root = ElementTree.fromstring(page_source.encode("utf-8"))
        parents = {child: parent for parent in root.iter() for child in parent}
        cards = []

        for button in root.iter():
            action = cls._label(button)
            if (
                button.get("class") != "android.widget.Button"
                or action not in ("Add Position", "Update Position")
            ):
                continue

            row = parents.get(button)
            row_label = cls._label(row) if row is not None else ""
            parts = [part.strip() for part in row_label.splitlines() if part.strip()]
            if not parts:
                raise AssertionError(f"{action} button has no associated sport label")
            current_position = parts[1] if len(parts) > 1 else None
            if action == "Update Position" and current_position is None:
                raise AssertionError(f"{parts[0]} has Update Position but no readable current position")
            cards.append(
                SportPositionCard(
                    sport=parts[0],
                    accessibility_label=row_label,
                    current_position=current_position,
                    action=action,
                )
            )
        return cards

    @classmethod
    def parse_position_options(cls, page_source):
        """Return clickable position labels shown between picker title and save."""
        root = ElementTree.fromstring(page_source.encode("utf-8"))
        options = []
        in_picker = False

        for node in root.iter():
            label = cls._label(node)
            if label == "Choose Style":
                in_picker = True
                continue
            if label == "Update Playing Style" and in_picker:
                break
            if (
                in_picker
                and node.get("clickable") == "true"
                and node.get("displayed") != "false"
                and node.get("class") == "android.view.View"
                and label
                and label not in options
            ):
                options.append(label)
        return options

    def _click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def is_present(self, locator):
        return bool(self.driver.find_elements(*locator))

    def open_from_home_profile(self):
        self.home.go_to_home()
        self._click(self.PROFILE_ICON)
        self.wait.until(EC.visibility_of_element_located(LogoutPage.DRAWER_GENERAL))
        self._click(self.MY_SPORT_POSITIONS)
        self.wait.until(EC.element_to_be_clickable(self.BACK_BUTTON))

    def return_to_home(self):
        self._click(self.BACK_BUTTON)
        self.wait.until(lambda _: self.home.is_on_home())

    def registered_sport_cards(self):
        return self.parse_sport_cards(self.driver.page_source)

    def open_position_picker(self, card):
        button_label = card.action
        row_button = (
            AppiumBy.XPATH,
            f"//*[@content-desc={self._xpath_literal(card.accessibility_label)}]"
            f"/android.widget.Button[@content-desc={self._xpath_literal(button_label)}]",
        )
        self._click(row_button)
        self.wait.until(EC.visibility_of_element_located(self.CHOOSE_STYLE))

    @staticmethod
    def _normalize(value):
        return " ".join(value.casefold().replace("-", " ").replace("/", " ").split())

    @classmethod
    def relevant_positions(cls, sport):
        normalized_sport = cls._normalize(sport)
        return cls.SPORT_POSITIONS.get(normalized_sport, ())

    def available_positions(self, sport, current_position=None):
        relevant = self.relevant_positions(sport)
        if not relevant:
            return []
        options = self.parse_position_options(self.driver.page_source)
        by_normalized_label = {self._normalize(option): option for option in options}
        options = [
            by_normalized_label[self._normalize(position)]
            for position in relevant
            if self._normalize(position) in by_normalized_label
        ]
        if current_position:
            current = self._normalize(current_position)
            options = [option for option in options if self._normalize(option) != current]
        return options

    def select_position(self, position):
        self._click((AppiumBy.ACCESSIBILITY_ID, position))

    def save_position(self):
        self._click(self.UPDATE_PLAYING_STYLE)

    def dismiss_position_picker(self):
        """Close the picker without saving when it has no suitable option."""
        self.driver.back()
        self.wait.until(EC.invisibility_of_element_located(self.CHOOSE_STYLE))

    def current_position_for_sport(self, sport):
        return next(
            (card.current_position for card in self.registered_sport_cards() if card.sport == sport),
            None,
        )

    @staticmethod
    def _xpath_literal(value):
        if "'" not in value:
            return f"'{value}'"
        if '"' not in value:
            return f'"{value}"'
        parts = value.split("'")
        return "concat(" + ', "\'", '.join(f"'{part}'" for part in parts) + ")"
