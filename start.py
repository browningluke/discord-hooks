import os

from discord_hooks.discordClient import DiscordClient

from discord_hooks.logger import create_logger
from discord_hooks.utils import is_docker

from discord_hooks.defaults import LOGGER_NAME


def loadToken():
    # Get discord token
    discordToken = os.getenv("DISCORD_TOKEN")
    if discordToken is None:
        raise Exception(
            "Discord token is not provided as an environment variable $DISCORD_TOKEN "
        )

    return discordToken


def main():
    logger = create_logger(LOGGER_NAME)

    logger.debug(f"Running in docker? {"YES" if is_docker() else "NO"}")

    discordToken = loadToken()

    logger.info("Creating Discord client...")
    DiscordClient().run(discordToken)


if __name__ == "__main__":
    main()
