import discord
from discord import app_commands
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MENSAGENS_PADRAO = int(os.getenv("MENSAGENS_PADRAO", 15))

# Novo cliente Gemini
client = genai.Client(api_key=GEMINI_API_KEY)

intents = discord.Intents.default()
intents.message_content = True

bot = discord.Client(intents=intents)
tree = app_commands.CommandTree(bot)

@bot.event
async def on_ready():
    await tree.sync()
    print(f'✅ Bot online como {bot.user}')

@tree.command(name="resumir", description="Resume as últimas mensagens do canal")
@app_commands.describe(quantidade="Quantidade de mensagens para resumir (padrão 15)")
async def resumir(interaction: discord.Interaction, quantidade: int = None):
    await interaction.response.defer()

    qtd = quantidade or MENSAGENS_PADRAO
    channel = interaction.channel

    messages = [message async for message in channel.history(limit=qtd)]

    if len(messages) < 3:
        await interaction.followup.send("❌ Poucas mensagens para fazer um bom resumo.")
        return

    historico = []
    for msg in reversed(messages):
        if msg.content and msg.content.strip():
            autor = msg.author.display_name or msg.author.name
            historico.append(f"{autor}: {msg.content.strip()}")

    texto = "\n".join(historico)

    prompt = f"""Você é um ótimo resumidor de conversas do Discord.
Resuma de forma clara, objetiva e natural em português brasileiro o que as pessoas estavam falando:

{texto}

Resumo:"""

    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )
        
        resumo = response.text.strip()

        embed = discord.Embed(
            title="📋 Resumo da Conversa",
            description=resumo,
            color=0x00ff88
        )
        embed.set_footer(text=f"Últimas {len(messages)} mensagens • #{channel.name}")

        await interaction.followup.send(embed=embed)

    except Exception as e:
        await interaction.followup.send(f"❌ Erro ao gerar resumo: {str(e)}")

bot.run(TOKEN)
