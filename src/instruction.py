import pygame
from backgrounds import Backgrounds


class InstructionsScreen:

    def __init__(self):

        # our fonts
        self.title_font = pygame.font.SysFont(
            "monospace", 36, bold=True
        )
        self.heading_font = pygame.font.SysFont(
            "monospace", 24, bold=True
        )
        self.text_font = pygame.font.SysFont(
            "monospace", 20, bold=True
        )
        self.hint_font = pygame.font.SysFont(
            "monospace", 12
        )

        # lilys picked colors
        self.PURPLE = (200, 203, 182)
        self.DARK_PURPLE = (244, 219, 219)
        self.TEXT = (255, 255, 255)
        self.WHITE = (131, 143, 218)
        self.SHADOW = (255, 255, 255)
        self.HIGHLIGHT = (232, 180, 184)
        self.CREAM = (255, 255, 238)

        self.backgrounds = None
        self.screen_size = None
        self.back_button = None

    def handle_event(self, event, screen):

        width, height = screen.get_size()

        self.back_button = pygame.Rect(
            width // 2 - 85,
            height - 65,
            170,
            42
        )

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                return "menu"

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                if self.back_button.collidepoint(event.pos):
                    return "menu"

        return None

    def draw(self, screen):

        width, height = screen.get_size()

        # here to Update background when screen size changes
        if self.screen_size != screen.get_size():

            self.backgrounds = Backgrounds(screen.get_size())
            self.screen_size = screen.get_size()

        self.back_button = pygame.Rect(
            width // 2 - 85,
            height - 65,
            170,
            42
        )

        self.backgrounds.draw(screen, "instructions")


        panel_width = min(650, width - 50)
        panel_height = height - 175

        panel = pygame.Rect(
            (width - panel_width) // 2,
            90,
            panel_width,
            panel_height
        )

        # Pixel shadow :)
        pygame.draw.rect(
            screen,
            self.SHADOW,
            panel.move(7, 7),
            3
        )

        # Outer border heres
        pygame.draw.rect(
            screen,
            self.HIGHLIGHT,
            panel,
            3
        )

        # Inner border too
        inner_panel = panel.inflate(-10, -10)

        pygame.draw.rect(
            screen,
            self.PURPLE,
            inner_panel,
            2
        )

        # Title of the instructions
        title = self.title_font.render(
            "HOW TO PLAY",
            False,
            self.WHITE
        )

        screen.blit(
            title,
            title.get_rect(
                center=(width // 2, 48)
            )
        )

        # La Content ;)
        x = panel.left + 25
        y = panel.top + 18

        line_gap = 22

        def draw_heading(text):

            nonlocal y

            heading = self.heading_font.render(
                text,
                False,
                self.HIGHLIGHT
            )

            screen.blit(heading, (x, y))
            y += 29

        def draw_lines(lines):

            nonlocal y

            for line in lines:

                text = self.text_font.render(
                    line,
                    False,
                    self.WHITE
                )

                screen.blit(text, (x, y))
                y += line_gap


        draw_heading("OBJECTIVE")

        draw_lines([
            "Navigate through the maze and collect all the dots.",
            "Avoid ghosts and try to survive!"
        ])

        y += 5


        pygame.draw.line(
            screen,
            self.HIGHLIGHT,
            (x, y),
            (panel.right - 25, y),
            2
        )

        y += 12


        draw_heading("CONTROLS")

        controls = [
            ("UP", "Move up"),
            ("DOWN", "Move down"),
            ("LEFT", "Move left"),
            ("RIGHT", "Move right")
        ]

        for key, description in controls:

            key_surface = self.heading_font.render(
                f"[{key}]",
                False,
                self.HIGHLIGHT
            )

            desc_surface = self.text_font.render(
                description,
                False,
                self.WHITE
            )

            screen.blit(key_surface, (x + 10, y))
            screen.blit(desc_surface, (x + 115, y + 3))

            y += 25

        esc_text = self.text_font.render(
            "ESC - Return to the main menu",
            False,
            self.WHITE
        )

        screen.blit(esc_text, (x + 10, y))

        y += 30

        # GAME RULES by lilyy
        draw_heading("GAME RULES")

        draw_lines([
            "Collect dots to earn points.",
            "Avoid ghosts; touching them can cost you a life.",
            "Power pellets let you eat ghosts temporarily.",
            "Collect all required dots to win the level.",
            "The game ends when you lose all your lives."
        ])

        mouse = pygame.mouse.get_pos()
        hovered = self.back_button.collidepoint(mouse)

        button_color = (
            self.PURPLE if not hovered
            else (169, 174, 89)
        )

        pygame.draw.rect(
            screen,
            self.SHADOW,
            self.back_button.move(4, 4)
        )


        pygame.draw.rect(
            screen,
            button_color,
            self.back_button
        )

        pygame.draw.rect(
            screen,
            self.HIGHLIGHT,
            self.back_button,
            3
        )

        back_text = self.heading_font.render(
            "BACK",
            False,
            self.WHITE
        )

        screen.blit(
            back_text,
            back_text.get_rect(
                center=self.back_button.center
            )
        )


        hint = self.hint_font.render(
            "PRESS ESC OR CLICK BACK TO RETURN",
            False,
            self.WHITE
        )

        screen.blit(
            hint,
            hint.get_rect(
                center=(width // 2, height - 12)
            )
        )
