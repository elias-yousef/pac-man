import pygame
from backgrounds import Backgrounds


class HighscoresScreen:

    def __init__(self, scores):

        self.scores = scores

        # Fonts
        self.title_font = pygame.font.SysFont(
            "monospace", 34, bold=True
        )
        self.text_font = pygame.font.SysFont(
            "monospace", 17
        )
        self.score_font = pygame.font.SysFont(
            "monospace", 17, bold=True
        )
        self.hint_font = pygame.font.SysFont(
            "monospace", 12
        )
        self.rank_font = pygame.font.SysFont(
            "monospace", 18, bold=True
        )

        # Colors - unchanged
        self.PURPLE = (153, 102, 204)
        self.DARK_PURPLE = (76, 54, 91)
        self.TEXT = (70, 50, 75)
        self.WHITE = (255, 255, 255)
        self.SHADOW = (45, 30, 55)
        self.HIGHLIGHT = (220, 195, 240)

        self.GOLD = (240, 195, 70)
        self.SILVER = (185, 195, 210)
        self.BRONZE = (195, 130, 85)

        self.backgrounds = None
        self.back_button = None
        self.screen_size = None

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
            if (
                event.button == 1
                and self.back_button.collidepoint(event.pos)
            ):
                return "menu"

        return None

    def draw(self, screen):

        width, height = screen.get_size()

        # Reload background if window size changes
        if self.screen_size != screen.get_size():

            self.backgrounds = Backgrounds(screen.get_size())
            self.screen_size = screen.get_size()

        # Back button
        self.back_button = pygame.Rect(
            width // 2 - 85,
            height - 65,
            170,
            42
        )

        # Background
        self.backgrounds.draw(screen, "highscores")

        # Main panel
        panel_width = min(520, width - 40)
        panel_height = min(450, height - 160)

        panel = pygame.Rect(
            (width - panel_width) // 2,
            105,
            panel_width,
            panel_height
        )

        # Pixel shadow
        pygame.draw.rect(
            screen,
            self.SHADOW,
            panel.move(7, 7)
        )

        # Panel body
        pygame.draw.rect(
            screen,
            self.DARK_PURPLE,
            panel
        )

        # Pixel border
        pygame.draw.rect(
            screen,
            self.HIGHLIGHT,
            panel,
            3
        )

        inner_panel = panel.inflate(-10, -10)

        pygame.draw.rect(
            screen,
            self.PURPLE,
            inner_panel,
            2
        )

        # Title
        title = self.title_font.render(
            "HIGH SCORES",
            False,
            self.WHITE
        )

        screen.blit(
            title,
            title.get_rect(center=(width // 2, 55))
        )

        # Column headings
        heading_y = panel.top + 22

        rank_heading = self.hint_font.render(
            "RANK", False, self.HIGHLIGHT
        )

        name_heading = self.hint_font.render(
            "PLAYER", False, self.HIGHLIGHT
        )

        score_heading = self.hint_font.render(
            "SCORE", False, self.HIGHLIGHT
        )

        screen.blit(rank_heading, (panel.left + 22, heading_y))
        screen.blit(name_heading, (panel.left + 100, heading_y))

        screen.blit(
            score_heading,
            score_heading.get_rect(
                midright=(panel.right - 22, heading_y + 8)
            )
        )

        # No scores
        if not self.scores:

            message = self.text_font.render(
                "NO SCORES YET!", False, self.WHITE
            )

            screen.blit(
                message,
                message.get_rect(center=panel.center)
            )

            sub_message = self.hint_font.render(
                "START PLAYING TO ENTER THE RANKING",
                False,
                self.HIGHLIGHT
            )

            screen.blit(
                sub_message,
                sub_message.get_rect(
                    center=(panel.centerx, panel.centery + 30)
                )
            )

        else:

            row_height = 37
            row_gap = 7

            start_y = panel.top + 55

            available_height = panel.bottom - 15 - start_y

            max_rows = max(
                0,
                (available_height + row_gap)
                // (row_height + row_gap)
            )

            for index, entry in enumerate(self.scores[:max_rows]):

                y = start_y + index * (row_height + row_gap)

                row = pygame.Rect(
                    panel.left + 15,
                    y,
                    panel.width - 30,
                    row_height
                )

                row_color = (
                    self.PURPLE if index % 2 == 0
                    else self.DARK_PURPLE
                )

                pygame.draw.rect(screen, row_color, row)

                pygame.draw.rect(
                    screen,
                    self.HIGHLIGHT,
                    row,
                    1
                )

                # Rank colors
                if index == 0:
                    rank_color = self.GOLD
                elif index == 1:
                    rank_color = self.SILVER
                elif index == 2:
                    rank_color = self.BRONZE
                else:
                    rank_color = self.WHITE

                # Rank
                rank_text = self.rank_font.render(
                    f"{index + 1:02}",
                    False,
                    rank_color
                )

                screen.blit(
                    rank_text,
                    rank_text.get_rect(
                        midleft=(row.left + 12, row.centery)
                    )
                )

                # Player name
                name_surface = self.text_font.render(
                    str(entry["name"]),
                    False,
                    self.WHITE
                )

                screen.blit(
                    name_surface,
                    name_surface.get_rect(
                        midleft=(row.left + 75, row.centery)
                    )
                )

                # Score badge
                score_text = self.score_font.render(
                    f'{entry["score"]:,}',
                    False,
                    self.GOLD if index == 0 else self.WHITE
                )

                badge_width = score_text.get_width() + 16

                badge = pygame.Rect(
                    row.right - badge_width - 8,
                    row.top + 5,
                    badge_width,
                    row.height - 10
                )

                pygame.draw.rect(
                    screen,
                    self.DARK_PURPLE,
                    badge
                )

                pygame.draw.rect(
                    screen,
                    self.HIGHLIGHT,
                    badge,
                    1
                )

                screen.blit(
                    score_text,
                    score_text.get_rect(center=badge.center)
                )

        # Back button
        mouse = pygame.mouse.get_pos()

        hovered = self.back_button.collidepoint(mouse)

        button_color = (
            (190, 145, 220) if hovered
            else self.PURPLE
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

        back_text = self.text_font.render(
            "BACK",
            False,
            self.WHITE
        )

        screen.blit(
            back_text,
            back_text.get_rect(center=self.back_button.center)
        )

        # Hint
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
