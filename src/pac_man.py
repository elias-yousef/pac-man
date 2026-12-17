import sys
import pygame
from display_highscore import HighscoresScreen
from pathlib import Path
from parser import ConfigError, parser
from menu import MenuScreen
from instruction import InstructionsScreen
from Characters import Game
from screen import EndScreen
from pause import pause

class App:
    def __init__(self, config):

        self.config = config
        self.running = True
        self.end_screen = None
        self.screen = pygame.display.set_mode(
            (600, 660),
            pygame.RESIZABLE
        )
        pygame.display.set_caption("Pac-Man")

        self.clock = pygame.time.Clock()

        self.state = "menu"

        self.menu = MenuScreen()

        self.instructions = None
        self.highscores = None
        self.game = None
    def change_state(self, new_state):

        if new_state == "game":
            self.game = Game(config=self.config)
            self.state = "game"

        elif new_state == "highscores":
            self.menu.manager.load_scores()
            scores = self.menu.manager.get_scores()
            self.highscores = HighscoresScreen(scores)
            self.state = "highscores"

        elif new_state == "instructions":
            self.instructions = InstructionsScreen()
            self.state = "instructions"

        elif new_state == "menu":
            self.state = "menu"

        elif new_state == "quit":
            self.running = False
    def handle_events(self):

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                self.running = False
                continue

            if event.type == pygame.VIDEORESIZE:
                self.screen = pygame.display.set_mode(
                    event.size,
                    pygame.RESIZABLE
                )
                continue

            if self.state == "menu":

                result = self.menu.handle_event(event)

                if result:
                    self.change_state(result)
            elif self.state == "highscores":

                result = self.highscores.handle_event(
                    event,
                    self.screen
                    )

                if result:
                    self.change_state(result)
            
            elif self.state == "instructions":

                result = self.instructions.handle_event(event, self.screen)

                if result:
                    self.change_state(result)
            elif self.state == "game":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_F1:
                        self.game.CHEAT_MODE = not self.game.CHEAT_MODE
                        print(self.game.CHEAT_MODE)
                    if event.key == pygame.K_F2 and self.game.CHEAT_MODE:
                        self.game.INVINCIBIL = not self.game.INVINCIBIL
                        print(self.game.INVINCIBIL)
                    elif event.key == pygame.K_F3 and self.game.CHEAT_MODE:
                        self.game.SKIP_LEVEL = True
                    elif event.key == pygame.K_F4 and self.game.CHEAT_MODE:
                        self.game.BOOST = not self.game.BOOST
                    elif event.key == pygame.K_ESCAPE:
                        self.game.draw_game(self.screen)
                        pygame.display.flip()

                        paused_at = pygame.time.get_ticks()

                        action = pause(self.screen)
                        self.game.start_time += (
                            pygame.time.get_ticks() - paused_at
                        )
                        if action == "menu":
                            self.game = None
                            self.state = "menu"
                    else:
                        self.game.pacman.next_direction = event.key


            elif self.state in ("game_over", "victory"):
                result = self.end_screen.handle_event(event)
                if result == "menu":
                    self.end_screen = None
                    self.game = None
                    self.state = "menu"

                elif result == "quit":
                    self.running = False
    def update(self):

        if self.state == "game":

            self.game.update()

            if ((self.game.pacman.lives <= 0)
                 or (self.game.remaining_time <= 0)):

                self.end_screen = EndScreen(
                    self.game.score,
                    self.game.highscores,
                    victory=False
                )

                self.state = "game_over"

            elif self.game.won:

                self.end_screen = EndScreen(
                    self.game.score,
                    self.game.highscores,
                    victory=True
                )

                self.state = "victory"
    def draw(self):

        if self.state == "menu":
            self.menu.draw(self.screen)

        elif self.state == "highscores":
            self.highscores.draw(self.screen)

        elif self.state == "instructions":
            self.instructions.draw(self.screen)

        elif self.state == "game":
            self.game.draw_game(self.screen)

        elif self.state in ("game_over", "victory"):
            self.end_screen.draw(self.screen)
    def run(self):

        while self.running:

            self.handle_events()

            self.update()

            self.draw()

            pygame.display.flip()

            self.clock.tick(60)


def main():

    if len(sys.argv) != 2:
        print(
            "Usage: python3 pac-man.py <config_file.json>",
            file=sys.stderr
        )
        sys.exit(1)

    try:
        config = parser(sys.argv[1])

    except ConfigError as error:
        print(f"Configuration Error: {error}", file=sys.stderr)
        sys.exit(1)

    pygame.init()

    app = App(config)
    app.run()

    pygame.quit()


if __name__ == "__main__":
    main()

