import pygame
#import sys
from pathlib import Path
#from instruction import display_instructions
#from display_highscore import display_highscores
from highscore import HighscoreManager
from backgrounds import Backgrounds
#from Charcacters import Game

#font = pygame.font.SysFont("monospace", 22, bold=True)


class PixelButton:

    def __init__(self, text, rect, colors, font):
        self.text = text
        self.rect = pygame.Rect(rect)
        self.colors = colors
        self.font = font

    def draw(self, surface):

        mouse = pygame.mouse.get_pos()
        hovered = self.rect.collidepoint(mouse)

        color = self.colors["hover"] if hovered else self.colors["normal"]

        # Pixel shadow
        shadow = self.rect.move(5, 5)
        pygame.draw.rect(
            surface,
            self.colors["shadow"],
            shadow
        )

        # Button body
        pygame.draw.rect(
            surface,
            color,
            self.rect
        )

        # Pixel border
        pygame.draw.rect(
            surface,
            self.colors["border"],
            self.rect,
            4
        )

        # Inner highlight
        inner = self.rect.inflate(-10, -10)

        pygame.draw.rect(
            surface,
            self.colors["highlight"],
            inner,
            2
        )

        # Text
        text_surface = self.font.render(
            self.text,
            False,
            self.colors["text"]
        )

        text_rect = text_surface.get_rect(
            center=self.rect.center
        )

        surface.blit(text_surface, text_rect)

    def is_clicked(self, event):

        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )


# Temporary palette - replace with your image colors later
BUTTON_COLORS = {
    "play": {
        "normal": (180, 120, 140),
        "hover": (220, 155, 175),
        "border": (75, 45, 60),
        "shadow": (45, 30, 40),
        "highlight": (235, 190, 200),
        "text": (255, 245, 230)
    },

    "score": {
        "normal": (145, 125, 175),
        "hover": (185, 160, 215),
        "border": (60, 45, 85),
        "shadow": (35, 25, 55),
        "highlight": (210, 195, 235),
        "text": (255, 245, 230)
    },

    "inst": {
        "normal": (115, 145, 175),
        "hover": (150, 185, 220),
        "border": (40, 65, 90),
        "shadow": (25, 40, 55),
        "highlight": (190, 215, 235),
        "text": (255, 245, 230)
    },

    "quit": {
        "normal": (125, 155, 125),
        "hover": (165, 195, 155),
        "border": (45, 75, 45),
        "shadow": (25, 45, 25),
        "highlight": (195, 220, 180),
        "text": (255, 245, 230)
    }
}
class MenuScreen:

    def __init__(self):
        self.font = pygame.font.SysFont(
            "monospace", 22, bold=True
        )

        score_file = Path(__file__).resolve().parent / "score.json"

        self.manager = HighscoreManager(str(score_file))
        self.backgrounds = None

        self.buttons = []

    def create_buttons(self, screen):

        width, height = screen.get_size()

        center_x = width // 2
        center_y = height // 2

        button_width = 300
        button_height = 55

        self.buttons = [
            PixelButton(
                "START GAME",
                (center_x - 150, center_y - 110,
                 button_width, button_height),
                BUTTON_COLORS["play"],
                self.font
            ),

            PixelButton(
                "HIGH SCORES",
                (center_x - 150, center_y - 40,
                 button_width, button_height),
                BUTTON_COLORS["score"],
                self.font
            ),

            PixelButton(
                "INSTRUCTIONS",
                (center_x - 150, center_y + 30,
                 button_width, button_height),
                BUTTON_COLORS["inst"],
                self.font
            ),

            PixelButton(
                "EXIT",
                (center_x - 150, center_y + 100,
                 button_width, button_height),
                BUTTON_COLORS["quit"],
                self.font
            )
        ]

    def handle_event(self, event):

        for button, state in zip(
            self.buttons,
            ["game", "highscores", "instructions", "quit"]
        ):
            if button.is_clicked(event):
                return state

        return None

    def draw(self, screen):

        if self.backgrounds is None:
            self.backgrounds = Backgrounds(screen.get_size())

        self.create_buttons(screen)

        self.backgrounds.draw(screen, "menu")

        for button in self.buttons:
            button.draw(screen)

