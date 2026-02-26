import os
import logging

import discord
from discord import app_commands
from discord.ext import commands

from services.orchestrator import Orchestrator
from config.settings import DISCORD_TOKEN

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    logger.info(f"Logged in as {bot.user} (ID: {bot.user.id})")
    logger.info(f"Connected to {len(bot.guilds)} guilds")
    try:
        synced = await bot.tree.sync()
        logger.info(f"Synced {len(synced)} commands")
    except Exception as e:
        logger.error(f"Sync error: {e}")


@bot.tree.command(name="analyze", description="Analyze a GitHub repository and generate README")
@app_commands.describe(repo_url="GitHub repository URL to analyze")
async def analyze(interaction: discord.Interaction, repo_url: str):
    try:
        await interaction.response.defer()
        if not repo_url.startswith("https://github.com/"):
            await interaction.followup.send("Please provide a valid GitHub URL.")
            return
        await interaction.followup.send("Analyzing repository, this may take up to a minute...")
        os.makedirs("tmp", exist_ok=True)
        orchestrator = Orchestrator()
        logger.info(f"Starting analysis for: {repo_url}")
        result = await orchestrator.run(repo_url)
        analysis = result["analysis"]
        qa_result = result["qa_result"]

        color = 0x00FF00 if qa_result.passed else 0xFF0000
        embed = discord.Embed(
            title=analysis.repo_name,
            description=analysis.summary,
            color=color
        )
        embed.add_field(name="Tech Stack", value=", ".join(analysis.tech_stack), inline=False)
        embed.add_field(
            name="QA Result",
            value="Passed" if qa_result.passed else f"Failed — {len(qa_result.issues)} issues",
            inline=False
        )
        if qa_result.issues:
            issues_text = "\n".join(
                f"[{issue.severity}] {issue.section}: {issue.claim}"
                for issue in qa_result.issues
            )
            embed.add_field(name="Issues Found", value=issues_text, inline=False)
        logger.info("Analysis complete")
        with open("tmp/README.md", "w", encoding="utf-8") as f:
            f.write(result["readme"])
        await interaction.followup.send(embed=embed, file=discord.File("tmp/README.md"))
        os.remove("tmp/README.md")
    except Exception as e:
        logger.error(f"Error during analysis: {e}", exc_info=True)
        await interaction.followup.send(f"An error occurred while analyzing the repository: {e}")


@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    logger.error(f"Command error: {error}")
    if not interaction.response.is_done():
        await interaction.response.send_message("An error occurred, please try again.", ephemeral=True)
    else:
        await interaction.followup.send("An error occurred, please try again.", ephemeral=True)


bot.run(DISCORD_TOKEN)
