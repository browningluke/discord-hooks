import asyncio, discord, logging, os

from .plugins import load_plugin
from .config import load_config
from .logger import create_logger
from .utils import is_docker

from .defaults import LOGGER_NAME, CONIFG_PATH

logger = logging.getLogger(LOGGER_NAME)
CONIFG_PATH = os.getenv("CONFIG_PATH", CONIFG_PATH)


class DiscordClient(discord.Client):

    def __init__(self):
        self._loop = asyncio.get_event_loop()

        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(loop=self._loop, intents=intents)

        self.config = {}
        self._setup_config()

        self.plugins = {}
        self._setup_plugins()

        self._setup()

    def _setup_config(self):
        self._config = load_config(CONIFG_PATH)

        self._listeningChannels = self._config["channel_mappings"].keys()
        logger.info(f"Monitoring channels: {self._listeningChannels}")

        self._whitelistUsers = self._config["whitelist_users"]
        logger.info(f"Whitelisted users: {self._whitelistUsers}")

        self._adminUsers = self._config["admin_users"]
        logger.info(f"Admin users: {self._adminUsers}")

    def _setup_plugins(self):
        # Find plugins
        plugins = set()
        for _, mapping in self._config["channel_mappings"].items():
            for plugin in mapping:
                plugins.add(plugin["plugin_name"])
        logger.info(f"Plugins: {plugins}")

        # Setup plugins
        for plugin in plugins:
            try:
                self.plugins[plugin] = load_plugin(
                    plugin, {"logger": create_logger(plugin), "is_docker": is_docker}
                )
            except Exception as e:
                logger.warning(f"Failed to load plugin `{plugin}`. Reason: {e}")

        logger.info("Loaded plugins!")

    def _setup(self):
        @self.event
        async def on_ready():
            logger.info(f"Logged in as {self.user}")

        @self.event
        async def on_message(message):
            # Ignore myself
            if message.author.id == self.user.id:
                return

            # Check if message is a command message
            if str(message.author.id) in self._adminUsers:
                if message.content == "!reload":
                    # await message.reply("Reloading plugins...")
                    await message.add_reaction("🔄")
                    try:
                        self._reload()
                    except Exception as e:
                        await message.clear_reactions()
                        await message.add_reaction("❌")
                        raise e
                    await message.clear_reactions()
                    await message.add_reaction("✅")
                    # await message.reply("Done!")
                    return

            if str(message.channel.id) not in self._listeningChannels:
                logger.info(f"Ignoring (outside channel): {message.content}")
                return

            if str(message.author.id) not in self._whitelistUsers:
                logger.info(f"Ignoring (non-whitelisted user): {message.author.id}")
                return

            if not message.author.bot:
                logger.info("User is not a bot, asking for confirmation...")
                await self.wait_for_confirmation(message)

            # Clear reactions
            reaction_list = []
            for x in message.reactions:
                if x.count > 1 and str(x.emoji) != "📥":
                    reaction_list.append(x)

            await message.clear_reactions()
            await message.add_reaction("🔄")

            run_status = []

            for mapping in self._config["channel_mappings"][str(message.channel.id)]:
                # Get plugin run func
                plugin = self.plugins[mapping["plugin_name"]]
                run = plugin[1]

                # Run hook
                try:
                    status = await run(mapping["args"], message, self._loop)
                    if not status:
                        raise Exception()
                except Exception as e:
                    run_status.append((mapping, False, e))
                    logger.error(e, exc_info=1)
                else:
                    run_status.append((mapping, True, None))

            if all(t[1] for t in run_status):
                # All jobs succeeded
                await message.clear_reactions()
                await message.add_reaction("✅")
            else:
                if all(not t[1] for t in run_status):
                    # All failed
                    await message.clear_reactions()
                    await message.add_reaction("❌")
                else:
                    # Some succeeded
                    await message.clear_reactions()
                    await message.add_reaction("⚠️")

                status_msg = "```\n"
                for x in run_status:
                    status_msg += (
                        f"{x[0]['plugin_name']}: {'SUCCEEDED' if x[1] else 'FAILED'}\n"
                    )
                    status_msg += f"{x[2]}\n\n" if x[2] else ""
                status_msg += "```"
                await self.reply_in_thread(message, status_msg, "Status report")

            for x in reaction_list:
                await message.add_reaction(x)

    def _reload(self):
        logger.info("Reloading config...")
        self.config = None
        self._setup_config()

        logger.info("Reloading plugins...")
        self.plugins = {}
        self._setup_plugins()

    async def wait_for_confirmation(self, message):
        await message.add_reaction("📥")
        # await message.add_reaction("↔️")
        # await message.add_reaction("↕️")

        try:
            reaction, user = await self.wait_for(
                "reaction_add",
                check=lambda reaction, user: user == message.author
                and str(reaction.emoji) == "📥"
                and reaction.message.id == message.id,
                timeout=(60 * 60 * 2),
            )
        except asyncio.TimeoutError:
            logger.warning(f"Reaction confirmation timed out for m.id: {message.id}")
            await message.remove_reaction("📥")
            return

    async def reply_in_thread(self, parent_message, content, thread_name):
        thread = await parent_message.create_thread(
            name=thread_name, auto_archive_duration=60
        )
        await thread.send(content=content)
        await thread.edit(archived=True)

    def run(self, token):
        try:
            self._loop.run_until_complete(self.start(token))
        except KeyboardInterrupt:
            logger.info("logger out")
            self._loop.run_until_complete(self.close())
            # cancel all tasks lingering
        finally:
            self._loop.close()
