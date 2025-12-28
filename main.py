import discord
from discord.ext import commands
from discord import app_commands
from discord.ui import View, Button, Modal, TextInput


TOKEN = "MTQ1NDkwNTUzMTk2NDg1MDMxNg.Guj3LK.AzYDZs7mnqa4RPjulUX0HM2_Kusm6Itb2lKYsc"


GUILD_ID = 1453383867300839508  # ID do servidor
FREE_AGENTS_CHANNEL_ID = 1453383868165128274  # Canal onde sai o anúncio

intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.messages = True
intents.message_content = True

bot = commands.Bot(command_prefix="/", intents=intents)

# ========================
# MEMÓRIA
# ========================
scrims_data = {}
contracts_data = {}

# ========================
# READY
# ========================
@bot.event
async def on_ready():
    guild = discord.Object(id=GUILD_ID)
    bot.tree.copy_global_to(guild=guild)
    await bot.tree.sync(guild=guild)
    print(f"✅ Bot conectado como {bot.user}")

# ========================
# SCRIM VIEW
# ========================
class ScrimView(View):
    def __init__(self, servidor: str):
        super().__init__(timeout=None)
        self.servidor = servidor

    @discord.ui.button(label="✅ Participar", style=discord.ButtonStyle.green)
    async def participar(self, interaction: discord.Interaction, button: Button):
        participantes = scrims_data.setdefault(self.servidor, {}).setdefault("participantes", [])

        if interaction.user.id in participantes:
            await interaction.response.send_message(
                "❌ Você já está inscrito.",
                ephemeral=True
            )
            return

        participantes.append(interaction.user.id)
        await interaction.response.send_message(
            "✅ Você entrou na scrim!",
            ephemeral=True
        )

# ========================
# CONTRACT VIEW
# ========================
class ContractView(View):
    def __init__(self, jogador_id: int):
        super().__init__(timeout=None)
        self.jogador_id = jogador_id

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.jogador_id:
            await interaction.response.send_message(
                "❌ Este contrato não é seu.",
                ephemeral=True
            )
            return False
        return True

    @discord.ui.button(label="✅ Aceitar", style=discord.ButtonStyle.green)
    async def aceitar(self, interaction: discord.Interaction, button: Button):
        contracts_data[self.jogador_id]["status"] = "Aceito"

        # Envia DM para o host
        host_id = contracts_data[self.jogador_id]["host_id"]
        host = bot.get_user(host_id)  # CORREÇÃO: pega o User global, funciona em DM
        if host:
            try:
                await host.send(
                    f"✅ O jogador {interaction.user.mention} aceitou o contrato do servidor "
                    f"**{contracts_data[self.jogador_id]['servidor']}**!"
                )
            except discord.Forbidden:
                pass

        # Desabilita os botões
        self.disable_all_items()

        # Edita a mensagem original para mostrar que o contrato foi aceito
        await interaction.response.edit_message(content="✅ Contrato aceito!", view=self)

    @discord.ui.button(label="❌ Recusar", style=discord.ButtonStyle.red)
    async def recusar(self, interaction: discord.Interaction, button: Button):
        contracts_data[self.jogador_id]["status"] = "Recusado"

        # Envia DM para o host
        host_id = contracts_data[self.jogador_id]["host_id"]
        host = bot.get_user(host_id)  # CORREÇÃO: pega o User global, funciona em DM
        if host:
            try:
                await host.send(
                    f"❌ O jogador {interaction.user.mention} recusou o contrato do servidor "
                    f"**{contracts_data[self.jogador_id]['servidor']}**."
                )
            except discord.Forbidden:
                pass

        # Desabilita os botões
        self.disable_all_items()

        # Edita a mensagem original para mostrar que o contrato foi recusado
        await interaction.response.edit_message(content="❌ Contrato recusado.", view=self)

# ========================
# FREE AGENT MODAL
# ========================
class FreeAgentModal(Modal, title="🎯 Cadastro Free Agent"):

    roblox = TextInput(
        label="Nome no Roblox",
        placeholder="Ex: FelipeeF",
        required=True
    )

    posicao = TextInput(
        label="Posição",
        placeholder="Ex: MC - Meio Campista",
        required=True
    )

    experiencia = TextInput(
        label="Experiência",
        placeholder="Ex: cbm, rofi, rff",
        required=True
    )

    sobre = TextInput(
        label="Sobre você",
        placeholder="Ex: player maker",
        style=discord.TextStyle.paragraph,
        required=False
    )

    async def on_submit(self, interaction: discord.Interaction):
        channel = interaction.guild.get_channel(FREE_AGENTS_CHANNEL_ID)

        embed = discord.Embed(
            title="🎯 Jogador Disponível",
            color=discord.Color.green()
        )

        embed.set_author(name=interaction.user.name, icon_url=interaction.user.display_avatar.url)

        embed.add_field(
            name="👤 Jogador",
            value=f"Discord: {interaction.user.mention}\nRoblox: {self.roblox.value}",
            inline=False
        )

        embed.add_field(
            name="⚽ Posição",
            value=self.posicao.value,
            inline=False
        )

        embed.add_field(
            name="📜 Experiência",
            value=self.experiencia.value,
            inline=False
        )

        embed.add_field(
            name="📝 Sobre Mim",
            value=self.sobre.value or "Não informado",
            inline=False
        )

        embed.set_footer(text="Free Agent disponível")

        await channel.send(embed=embed)
        await interaction.response.send_message(
            "✅ Seu perfil foi publicado com sucesso!",
            ephemeral=True
        )

# ========================
# SLASH COMMANDS
# ========================
@bot.tree.command(name="freeagents", description="Cadastrar-se como free agent")
async def freeagents(interaction: discord.Interaction):
    await interaction.response.send_modal(FreeAgentModal())

@bot.tree.command(name="contract", description="Enviar contrato para um jogador")
@app_commands.describe(jogador="Jogador", servidor="Scrim / Servidor")
async def contract(interaction: discord.Interaction, jogador: discord.Member, servidor: str):

    contracts_data[jogador.id] = {
        "host_id": interaction.user.id,  # salva o ID do host
        "servidor": servidor,
        "status": "Pendente"
    }

    embed = discord.Embed(
        title="📄 Proposta de Contrato",
        color=discord.Color.gold()
    )

    embed.add_field(
        name="👤 Host",
        value=interaction.user.mention,
        inline=False
    )

    embed.add_field(
        name="👔 Link do servidor",
        value=servidor,
        inline=False
    )

    embed.add_field(
        name="📌 Status",
        value="⏳ Pendente",
        inline=False
    )

    try:
        # 📩 ENVIA NO PRIVADO
        await jogador.send(
            embed=embed,
            view=ContractView(jogador.id)
        )

        # ✅ CONFIRMA NO CANAL
        await interaction.response.send_message(
            f"✅ Contrato enviado no privado de {jogador.mention}.",
            ephemeral=True
        )

    except discord.Forbidden:
        await interaction.response.send_message(
            "❌ Não consegui enviar DM. O jogador está com DMs fechadas.",
            ephemeral=True
        )

# ========================
# START BOT
# ========================
print("✅ Token carregado com sucesso")
TOKEN = "MTQ1NDkwNTUzMTk2NDg1MDMxNg.Guj3LK.AzYDZs7mnqa4RPjulUX0HM2_Kusm6Itb2lKYsc"
bot.run(TOKEN)
