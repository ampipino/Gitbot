
#@Pipin_o for more
import os
import logging
import shutil
import asyncio
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, CallbackQueryHandler, MessageHandler, filters
from database import init_db, add_project, get_user_projects, get_project, update_project_status, delete_project, set_github_token, get_github_token
from deployer import clone_repo, extract_zip, save_requirements, install_requirements, start_project, stop_project, get_logs, detect_entry_points
from github_manager import GitHubManager
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

ASCII_BANNER = """
```
███████╗██████╗ ██╗██████╗ ██████╗      ██████╗ ███████╗
██╔════╝██╔══██╗██║██╔══██╗╚════██╗    ██╔═══██╗██╔════╝
███████╗██████╔╝██║██║  ██║ █████╔╝    ██║   ██║███████╗
╚════██║██╔═══╝ ██║██║  ██║ ╚═══██╗    ██║   ██║╚════██║
███████║██║     ██║██████╔╝██████╔╝    ╚██████╔╝███████║
╚══════╝╚═╝     ╚═╝╚═════╝ ╚═════╝      ╚═════╝ ╚══════╝
      [ SYSTEM ADMINISTRATOR: @spid_3r ]
```
"""

def get_progress_bar(percentage):
    filled = int(percentage / 10)
    bar = "▓" * filled + "░" * (10 - filled)
    return f"[{bar}] {percentage}%"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📂 Deploy Project", callback_data="menu_deploy"),
         InlineKeyboardButton("🖥️ My Projects", callback_data="menu_list")],
        [InlineKeyboardButton("🐙 GitHub Nexus", callback_data="menu_github"),
         InlineKeyboardButton("👤 My Profile", callback_data="menu_profile")],
        [InlineKeyboardButton("⚙️ System Info", callback_data="menu_sysinfo")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    msg_text = f"{ASCII_BANNER}\nWelcome to **SPID3R-OS v1.0**\nThe ultimate hacker terminal for bot hosting.\n\nSelect a module to begin:"
    if update.message:
        await update.message.reply_text(msg_text, reply_markup=reply_markup, parse_mode='Markdown')
    else:
        await update.callback_query.edit_message_text(msg_text, reply_markup=reply_markup, parse_mode='Markdown')

async def menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = update.effective_user.id

    if data == "menu_deploy":
        await query.edit_message_text(f"{ASCII_BANNER}\n**[ DEPLOYMENT MODULE ]**\n\nPlease send a GitHub URL or upload a ZIP file to begin.", parse_mode='Markdown')
        context.user_data['state'] = 'AWAITING_SOURCE'

    elif data == "menu_list":
        projects = get_user_projects(user_id)
        if not projects:
            keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data="menu_start")]]
            await query.edit_message_text("No active projects found.", reply_markup=InlineKeyboardMarkup(keyboard))
            return
        keyboard = []
        for p in projects:
            status_icon = "🟢" if p[5] == "running" else "🔴"
            keyboard.append([InlineKeyboardButton(f"{status_icon} {p[2]}", callback_data=f"manage_{p[0]}")])
        keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="menu_start")])
        await query.edit_message_text(f"{ASCII_BANNER}\n**[ PROJECT MANAGER ]**", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')

    elif data == "menu_github":
        token = get_github_token(user_id)
        if not token:
            await query.edit_message_text(f"{ASCII_BANNER}\n**[ GITHUB NEXUS ]**\n\nNo GitHub token found. Please send your Personal Access Token (PAT) to link your account.", parse_mode='Markdown')
            context.user_data['state'] = 'AWAITING_GITHUB_TOKEN'
        else:
            gh = GitHubManager(token)
            repos = gh.get_user_repos()
            if repos:
                keyboard = []
                for r in repos[:10]:
                    keyboard.append([InlineKeyboardButton(f"📦 {r['name']}", callback_data=f"ghrepo_{r['owner']['login']}_{r['name']}")])
                keyboard.append([InlineKeyboardButton("➕ Create Repo", callback_data="gh_create"), InlineKeyboardButton("⬅️ Back", callback_data="menu_start")])
                await query.edit_message_text(f"{ASCII_BANNER}\n**[ GITHUB REPOSITORIES ]**", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')
            else:
                await query.edit_message_text("Failed to fetch repositories. Token might be invalid.")

    elif data == "menu_profile":
        token = get_github_token(user_id)
        if not token:
            await query.edit_message_text("Please link your GitHub account first.")
            return
        gh = GitHubManager(token)
        profile = gh.get_user_profile()
        if profile:
            info = f"👤 **PROFILE: {profile['login']}**\n\nBio: `{profile['bio']}`\nRepos: `{profile['public_repos']}`\nFollowers: `{profile['followers']}`\nFollowing: `{profile['following']}`"
            keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data="menu_start")]]
            await query.edit_message_text(f"{ASCII_BANNER}\n{info}", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')

    elif data == "menu_start":
        await start(update, context)

async def github_repo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = update.effective_user.id
    token = get_github_token(user_id)
    gh = GitHubManager(token)

    if data.startswith("ghrepo_"):
        parts = data.split("_")
        owner, repo = parts[1], parts[2]
        keyboard = [
            [InlineKeyboardButton("🗑️ Delete Repo", callback_data=f"ghdel_{owner}_{repo}"), InlineKeyboardButton("⬆️ Push File", callback_data=f"ghpush_{owner}_{repo}")],
            [InlineKeyboardButton("📂 Files", callback_data=f"ghfiles_{owner}_{repo}"), InlineKeyboardButton("🌿 Branches", callback_data=f"ghbr_{owner}_{repo}")],
            [InlineKeyboardButton("🔀 Pull Requests", callback_data=f"ghpr_{owner}_{repo}"), InlineKeyboardButton("⚠️ Issues", callback_data=f"ghiss_{owner}_{repo}")],
            [InlineKeyboardButton("⬅️ Back", callback_data="menu_github")]
        ]
        await query.edit_message_text(f"{ASCII_BANNER}\n**GITHUB REPO: {repo}**\nOwner: `{owner}`\n\nWhat would you like to do?", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')

    elif data.startswith("ghbr_"):
        parts = data.split("_")
        owner, repo = parts[1], parts[2]
        branches = gh.get_branches(owner, repo)
        if branches:
            br_list = "\n".join([f"- {b['name']}" for b in branches])
            await query.edit_message_text(f"🌿 **BRANCHES IN `{repo}`**\n\n```\n{br_list}\n```", parse_mode='Markdown')
        else:
            await query.edit_message_text("Failed to fetch branches.")

    elif data.startswith("ghpr_"):
        parts = data.split("_")
        owner, repo = parts[1], parts[2]
        prs = gh.get_pull_requests(owner, repo)
        if prs:
            pr_list = "\n".join([f"#{p['number']} - {p['title']}" for p in prs])
            await query.edit_message_text(f"🔀 **PULL REQUESTS IN `{repo}`**\n\n```\n{pr_list}\n```", parse_mode='Markdown')
        else:
            await query.edit_message_text("No open pull requests.")

    elif data.startswith("ghiss_"):
        parts = data.split("_")
        owner, repo = parts[1], parts[2]
        issues = gh.get_issues(owner, repo)
        if issues:
            iss_list = "\n".join([f"#{i['number']} - {i['title']}" for i in issues])
            await query.edit_message_text(f"⚠️ **ISSUES IN `{repo}`**\n\n```\n{iss_list}\n```", parse_mode='Markdown')
        else:
            await query.edit_message_text("No open issues.")

    elif data.startswith("ghdel_"):
        parts = data.split("_")
        owner, repo = parts[1], parts[2]
        if gh.delete_repo(owner, repo):
            await query.edit_message_text(f"✅ Repository `{repo}` deleted successfully.")
        else:
            await query.edit_message_text(f"❌ Failed to delete repository `{repo}`.")

    elif data.startswith("ghpush_"):
        parts = data.split("_")
        owner, repo = parts[1], parts[2]
        context.user_data['gh_owner'], context.user_data['gh_repo'] = owner, repo
        await query.edit_message_text(f"⬆️ **PUSH MODULE**\n\nPlease send the file content as text to push to `{repo}`.")
        context.user_data['state'] = 'AWAITING_PUSH_CONTENT'

    elif data.startswith("ghfiles_"):
        parts = data.split("_")
        owner, repo = parts[1], parts[2]
        files = gh.get_repo_contents(owner, repo)
        if files:
            file_list = "\n".join([f"- {f['name']}" for f in files])
            await query.edit_message_text(f"📂 **FILES IN `{repo}`**\n\n```\n{file_list}\n```", parse_mode='Markdown')
        else:
            await query.edit_message_text("Failed to fetch files.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state = context.user_data.get('state')
    user_id = update.effective_user.id

    if state == 'AWAITING_GITHUB_TOKEN':
        token = update.message.text
        set_github_token(user_id, token)
        await update.message.reply_text("✅ GitHub Token linked successfully! Use /start to access GitHub Nexus.")
        context.user_data['state'] = None

    elif state == 'AWAITING_PUSH_CONTENT':
        context.user_data['push_content'] = update.message.text
        await update.message.reply_text("Enter the filename (e.g., README.md):")
        context.user_data['state'] = 'AWAITING_PUSH_FILENAME'

    elif state == 'AWAITING_PUSH_FILENAME':
        filename = update.message.text
        content = context.user_data['push_content']
        owner, repo = context.user_data['gh_owner'], context.user_data['gh_repo']
        token = get_github_token(user_id)
        gh = GitHubManager(token)
        if gh.push_file(owner, repo, filename, content):
            await update.message.reply_text(f"✅ File `{filename}` pushed to `{repo}` successfully!")
        else:
            await update.message.reply_text(f"❌ Failed to push file `{filename}`.")
        context.user_data.clear()

    elif state == 'AWAITING_SOURCE':
        if update.message.document and update.message.document.file_name.endswith('.zip'):
            file = await context.bot.get_file(update.message.document.file_id)
            zip_path = f"/tmp/{update.message.document.file_id}.zip"
            await file.download_to_drive(zip_path)
            context.user_data['zip_path'], context.user_data['source_type'] = zip_path, 'zip'
            await update.message.reply_text("Enter a name for your project:")
            context.user_data['state'] = 'AWAITING_PROJECT_NAME'
        elif update.message.text and update.message.text.startswith('http'):
            context.user_data['repo_url'], context.user_data['source_type'] = update.message.text, 'repo'
            await update.message.reply_text("Enter a name for your project:")
            context.user_data['state'] = 'AWAITING_PROJECT_NAME'

    elif state == 'AWAITING_PROJECT_NAME':
        context.user_data['project_name'] = update.message.text
        await update.message.reply_text(f"✅ Project {update.message.text} created!\n\n📦 Send requirements.txt or type 'skip':")
        context.user_data['state'] = 'AWAITING_REQUIREMENTS'

    elif state == 'AWAITING_REQUIREMENTS':
        project_name = context.user_data['project_name']
        source_type = context.user_data['source_type']
        project_path = os.path.join("/home/ubuntu/telegram_hosting_platform/projects", project_name)
        if source_type == 'zip': extract_zip(context.user_data['zip_path'], project_name)
        else: clone_repo(context.user_data['repo_url'], project_name)
        if update.message.text and update.message.text.lower() != 'skip': save_requirements(project_path, update.message.text)
        entry_points = detect_entry_points(project_path)
        if len(entry_points) == 1:
            context.user_data['entry_point'] = entry_points[0]
            await finalize_deployment(update, context)
        elif len(entry_points) > 1:
            keyboard = [[InlineKeyboardButton(ep, callback_data=f"ep_{ep}")] for ep in entry_points]
            await update.message.reply_text("🔍 Select entry point:", reply_markup=InlineKeyboardMarkup(keyboard))
            context.user_data['state'] = 'AWAITING_ENTRY_POINT_SELECTION'
        else:
            await update.message.reply_text("🔍 Enter entry point manually (e.g., bot.py):")
            context.user_data['state'] = 'AWAITING_ENTRY_POINT_MANUAL'

    elif state == 'AWAITING_ENTRY_POINT_MANUAL':
        context.user_data['entry_point'] = update.message.text
        await finalize_deployment(update, context)

async def finalize_deployment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    project_name, entry_point = context.user_data['project_name'], context.user_data['entry_point']
    project_path = os.path.join("/home/ubuntu/telegram_hosting_platform/projects", project_name)
    status_msg = await update.message.reply_text(f"🚀 **INITIALIZING SPID3R-OS DEPLOYMENT**\n\n{get_progress_bar(10)}\n\n```\n[SYSTEM] Booting environment...\n```", parse_mode='Markdown')
    logs = []
    last_update_time = asyncio.get_event_loop().time()
    def log_callback(line):
        nonlocal last_update_time
        logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] {line}")
        if len(logs) > 10: logs.pop(0)
        current_time = asyncio.get_event_loop().time()
        if current_time - last_update_time > 1.5:
            asyncio.run_coroutine_threadsafe(status_msg.edit_text(f"🚀 **DEPLOYING `{project_name}`**\n\n{get_progress_bar(50)}\n\n```\n{chr(10).join(logs)}\n```", parse_mode='Markdown'), asyncio.get_event_loop())
            last_update_time = current_time
    try:
        await asyncio.to_thread(install_requirements, project_path, log_callback)
        project_id = add_project(user_id, project_name, context.user_data.get('repo_url', 'ZIP Upload'), entry_point)
        pid = start_project(project_id, project_name, entry_point)
        await status_msg.edit_text(f"✅ **DEPLOYMENT COMPLETE**\n\n{get_progress_bar(100)}\n\n```\n[SYSTEM] Process started (PID {pid})\n[SYSTEM] Branded for @spid_3r\n```", parse_mode='Markdown')
    except Exception as e:
        await status_msg.edit_text(f"❌ **DEPLOYMENT FAILED**\n\n```\n{str(e)}\n```", parse_mode='Markdown')
    context.user_data.clear()

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = update.effective_user.id
    if data.startswith("manage_"):
        project_id = int(data.split("_")[1])
        project = get_project(project_id)
        stats = f"CPU: {project[7]}% | RAM: {project[8]}MB"
        keyboard = [[InlineKeyboardButton("▶️ Start", callback_data=f"start_{project_id}"), InlineKeyboardButton("⏹️ Stop", callback_data=f"stop_{project_id}")], [InlineKeyboardButton("📜 Logs", callback_data=f"logs_{project_id}"), InlineKeyboardButton("🗑️ Delete", callback_data=f"delete_{project_id}")], [InlineKeyboardButton("⬅️ Back", callback_data="menu_list")]]
        await query.edit_message_text(f"{ASCII_BANNER}\n**PROJECT: {project[2]}**\nStatus: `{project[5]}`\nResources: `{stats}`\n", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')
    elif data.startswith("start_"):
        project_id = int(data.split("_")[1])
        project = get_project(project_id)
        start_project(project_id, project[2], project[4])
        await query.edit_message_text(f"✅ Project `{project[2]}` started.")
    elif data.startswith("stop_"):
        project_id = int(data.split("_")[1])
        project = get_project(project_id)
        if project[6]:
            stop_project(project_id, project[6])
            await query.edit_message_text(f"⏹️ Project `{project[2]}` stopped.")
    elif data.startswith("logs_"):
        project_id = int(data.split("_")[1])
        project = get_project(project_id)
        logs = get_logs(project[2])
        await query.message.reply_text(f"📜 **LOGS: {project[2]}**\n\n```\n{logs[-4000:]}\n```", parse_mode='Markdown')
    elif data.startswith("delete_"):
        project_id = int(data.split("_")[1])
        project = get_project(project_id)
        if project[6]: stop_project(project_id, project[6])
        delete_project(project_id)
        await query.edit_message_text(f"🗑️ Project `{project[2]}` deleted.")

if __name__ == '__main__':
    init_db()
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_message))
    app.add_handler(CallbackQueryHandler(menu_handler, pattern="^menu_"))
    app.add_handler(CallbackQueryHandler(github_repo_handler, pattern="^gh"))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("@Pipin_o is running...")
    app.run_polling()
