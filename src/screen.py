import pygame


BG = (246, 243, 238)
PURPLE = (153, 102, 204)
DARK_PURPLE = (76, 54, 91)
PINK = (255, 182, 193)
WHITE = (255, 255, 255)
TEXT = (70, 50, 75)
MUTED = (140, 127, 148)
RED = (210, 80, 100)
GREEN = (100, 160, 120)


class EndScreen:

    def __init__(self, final_score, manager, victory=False):

        self.final_score = final_score
        self.manager = manager
        self.victory = victory

        self.player_name = ""
        self.message = ""
        self.saved = False

        self.title_font = pygame.font.SysFont(
            "Corbel", 54, bold=True
        )
        self.score_font = pygame.font.SysFont(
            "Corbel", 32, bold=True
        )
        self.text_font = pygame.font.SysFont(
            "Corbel", 25
        )
        self.small_font = pygame.font.SysFont(
            "Corbel", 18
        )

    def handle_event(self, event):

        if event.type == pygame.QUIT:
            return "quit"

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                return "menu"

            if not self.saved:

                if event.key == pygame.K_BACKSPACE:
                    self.player_name = self.player_name[:-1]

                elif event.key == pygame.K_RETURN:

                    if self.player_name.strip():
                        self.manager.add_score(
                            self.player_name.strip(),
                            self.final_score
                        )

                        self.saved = True
                        self.message = "Score saved successfully!"

                    else:
                        self.message = "Please enter your name."

                elif event.unicode.isalnum() or event.unicode == " ":
                    if len(self.player_name) < 10:
                        self.player_name += event.unicode

        return None

    def draw(self, screen):

        width, height = screen.get_size()

        screen.fill(BG)

        if self.victory:
            title = self.title_font.render(
                "VICTORY!", True, GREEN
            )
            subtitle = "Congratulations! You completed the game!"
        else:
            title = self.title_font.render(
                "GAME OVER", True, RED
            )
            subtitle = "Better luck next time!"

        screen.blit(
            title,
            title.get_rect(center=(width // 2, height // 2 - 140))
        )

        subtitle_surface = self.text_font.render(
            subtitle, True, DARK_PURPLE
        )

        screen.blit(
            subtitle_surface,
            subtitle_surface.get_rect(
                center=(width // 2, height // 2 - 80)
            )
        )

        score_surface = self.score_font.render(
            f"FINAL SCORE: {self.final_score}",
            True,
            PURPLE
        )

        screen.blit(
            score_surface,
            score_surface.get_rect(
                center=(width // 2, height // 2 - 25)
            )
        )

        name_label = self.text_font.render(
            "Enter your name:", True, TEXT
        )

        screen.blit(
            name_label,
            name_label.get_rect(
                center=(width // 2, height // 2 + 35)
            )
        )

        input_box = pygame.Rect(
            width // 2 - 140,
            height // 2 + 65,
            280,
            45
        )

        pygame.draw.rect(
            screen, WHITE, input_box, border_radius=8
        )

        pygame.draw.rect(
            screen, PURPLE, input_box, 2, border_radius=8
        )

        name_surface = self.text_font.render(
            self.player_name, True, TEXT
        )

        screen.blit(
            name_surface,
            name_surface.get_rect(center=input_box.center)
        )

        if not self.saved:
            hint_text = "Press ENTER to save your score"
        else:
            hint_text = "Press ESC to return to the menu"

        hint = self.small_font.render(
            hint_text, True, MUTED
        )

        screen.blit(
            hint,
            hint.get_rect(
                center=(width // 2, height // 2 + 135)
            )
        )

        if self.message:

            message_surface = self.small_font.render(
                self.message,
                True,
                GREEN if self.saved else RED
            )

            screen.blit(
                message_surface,
                message_surface.get_rect(
                    center=(width // 2, height // 2 + 175)
                )
            )
