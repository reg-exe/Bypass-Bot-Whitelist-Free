# 🤖 Proxy Whitelist Bot

A powerful Discord bot for managing IP address whitelists with JSONBin.io backend integration.

## ✨ Features

- **🔐 IP Management**: Add, remove, and check IP addresses
- **📅 Expiry System**: Set expiration dates for IP entries
- **👑 Multi-Owner Controls**: Multiple owners can manage the system
- **📊 JSON Export**: Easy data viewing in JSON format
- **📝 Activity Logging**: Comprehensive operation logs with embeds
- **⏸️ Pause/Resume**: Temporary system control
- **🔒 IP Validation**: Automatic IP format validation
- **🚀 JSONBin.io Integration**: Simple and fast database

## 🚀 Quick Deploy on Railway

[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/template?template=https://github.com/your-username/proxy-whitelist-bot)

### 1-Click Railway Deployment:

1. **Click the "Deploy on Railway" button above**
2. **Connect your GitHub account**
3. **Configure environment variables** (see below)
4. **Deploy automatically** - Railway handles everything!

## 🔧 Environment Variables

### For Railway Deployment:
Add these in your Railway project **Variables** tab:

```env
# JSONBin.io Configuration
JSONBIN_URL=your_jsonbin_url_here
JSONBIN_API_KEY=your_jsonbin_api_key_here

# Discord Configuration
DISCORD_BOT_TOKEN=your_discord_bot_token_here
LOG_CHANNEL_ID=your_log_channel_id_here
ALLOWED_CHANNEL=your_allowed_channel_id_here

# Owner Configuration (comma-separated Discord IDs)
OWNER_IDS=owner1_id,owner2_id,owner3_id
```

### For Local Development (.env file):
```env
# JSONBin.io Configuration
JSONBIN_URL=your_jsonbin_url_here
JSONBIN_API_KEY=your_jsonbin_api_key_here

# Discord Configuration
DISCORD_BOT_TOKEN=your_discord_bot_token_here
LOG_CHANNEL_ID=123456789012345678
ALLOWED_CHANNEL=123456789012345678

# Owner Configuration (comma-separated Discord IDs)
OWNER_IDS=123456789012345678,987654321098765432
```

## 📋 Bot Commands

### 🔵 Public Commands
| Command | Description | Usage |
|---------|-------------|--------|
| `/help` | Show all commands | `/help` |
| `/checkip` | Check IP in JSON format | `/checkip ip:192.168.1.100` |
| `/viewip` | View IP in box format | `/viewip ip:192.168.1.100` |
| `/listips` | List all IPs | `/listips` |
| `/addip` | Add new IP entry | `/addip ip:192.168.1.100 year:2024 month:12 day:31 comment:Premium` |

### 🟣 Owner Only Commands
| Command | Description | Usage |
|---------|-------------|--------|
| `/removeip` | Remove IP from whitelist | `/removeip ip:192.168.1.100` |
| `/pause` | Pause whitelist system | `/pause` |
| `/resume` | Resume whitelist system | `/resume` |

## 🛠️ Local Development

### Prerequisites
- Python 3.8+
- Discord Bot Token
- JSONBin.io Account

### Local Installation

1. **Clone the repository**
```bash
git clone https://github.com/your-username/proxy-whitelist-bot.git
cd proxy-whitelist-bot
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**
```bash
# Create .env file from example
cp .env.example .env

# Edit .env with your credentials
nano .env
```

4. **Run the bot**
```bash
python main.py
```

### For VPS/Hosting:
```bash
# Install Python and git
sudo apt update
sudo apt install python3 python3-pip git

# Clone and setup
git clone https://github.com/your-username/proxy-whitelist-bot.git
cd proxy-whitelist-bot
pip3 install -r requirements.txt

# Create .env file and add your variables
nano .env

# Run with process manager (using pm2)
npm install -g pm2
pm2 start main.py --name "proxy-whitelist-bot" --interpreter python3
pm2 startup
pm2 save
```

## 🗃️ JSONBin.io Setup

### 1. Create JSONBin Account
- Go to [JSONBin.io](https://jsonbin.io/)
- Sign up for a free account
- Verify your email address

### 2. Create Your Bin
```bash
# Create initial empty array using curl
curl -X POST "https://api.jsonbin.io/v3/b" \
  -H "Content-Type: application/json" \
  -H "X-Master-Key: your_master_key_here" \
  -d "[]"
```

### 3. Get Your Credentials
- **JSONBIN_URL**: Copy the URL from the response (format: `https://api.jsonbin.io/v3/b/your_bin_id`)
- **JSONBIN_API_KEY**: Your master key (starts with `$2a$10$`)

### 4. Data Structure
The bot expects this JSON structure:
```json
[
  {
    "ip": "192.168.1.100",
    "expiry": "2024-12-31",
    "comment": "Premium User"
  },
  {
    "ip": "10.0.0.50",
    "expiry": "2024-06-15", 
    "comment": "Admin"
  }
]
```

## 🔧 Configuration Details

### Environment Variables
| Variable | Description | Required | Example |
|----------|-------------|----------|---------|
| `DISCORD_BOT_TOKEN` | Your Discord bot token | ✅ | `MTEyMzQ1Njc4OTAxMTIzNDU2.G-8Pty.Z8UEYd` |
| `JSONBIN_URL` | Your JSONBin.io bin URL | ✅ | `https://api.jsonbin.io/v3/b/your_bin_id` |
| `JSONBIN_API_KEY` | JSONBin.io master key | ✅ | `$2a$10$your_master_key_here` |
| `LOG_CHANNEL_ID` | Discord channel ID for logs | ✅ | `123456789012345678` |
| `ALLOWED_CHANNEL` | Channel where commands work | ✅ | `123456789012345678` |
| `OWNER_IDS` | Comma-separated owner Discord IDs | ✅ | `123456789012345678,987654321098765432` |

### Discord Bot Setup
1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Create New Application
3. Go to "Bot" section
4. Create bot and copy token
5. Enable "Message Content Intent"
6. Invite bot with permissions:
   - `applications.commands`
   - `Send Messages`
   - `Read Message History`
   - `Embed Links`
   - `Use Slash Commands`

## 📁 Project Structure

```
proxy-whitelist-bot/
├── main.py              # Main bot application
├── requirements.txt     # Python dependencies
├── .env.example        # Environment variables template
├── .gitignore          # Git ignore rules
└── README.md           # This file
```

### requirements.txt
```txt
discord.py>=2.3.0
requests>=2.28.0
python-dotenv>=1.0.0
```

## 🎯 Usage Examples

### Add an IP:
```
/addip ip:192.168.1.100 year:2024 month:12 day:31 comment:Premium User
```

### Check an IP:
```
/checkip ip:192.168.1.100
```

### View IP Details:
```
/viewip ip:192.168.1.100
```

### List All IPs:
```
/listips
```

### Remove an IP (Owners Only):
```
/removeip ip:192.168.1.100
```

## 🔒 Security Features

- ✅ **IP Validation**: Automatically validates IP address format
- ✅ **Date Validation**: Ensures valid expiry dates
- ✅ **Multi-Owner System**: Multiple owners can manage the bot
- ✅ **Channel Restrictions**: Commands only work in specified channel
- ✅ **Ephemeral Responses**: Private confirmation messages
- ✅ **Activity Logging**: Comprehensive audit logs
- ✅ **Pause/Resume System**: Temporary system control

## 👑 Owner Management

### Adding Owners:
Edit the `OWNER_IDS` environment variable with comma-separated Discord IDs:
```env
OWNER_IDS=123456789012345678,987654321098765432,555666777888999000
```

### Finding Your Discord ID:
1. Enable Developer Mode in Discord Settings
2. Right-click on your username → Copy ID

## 🐛 Troubleshooting

### Common Issues

1. **Bot not responding**
   - Check if bot is online in Discord
   - Verify channel permissions
   - Check environment variables

2. **Commands not syncing**
   - Wait up to 1 hour for global command sync
   - Restart bot to force sync

3. **Database errors**
   - Verify JSONBin.io credentials
   - Check bin structure is an array `[]`
   - Ensure JSONBin has proper permissions

4. **Permission denied errors**
   - Verify your Discord ID is in OWNER_IDS
   - Check you're using commands in the allowed channel

### Logs & Monitoring
- **Railway**: Check logs in dashboard → Logs tab
- **Discord**: Monitor log channel for operation logs
- **JSONBin.io**: Verify data updates in your bin

## 🔄 Updates & Maintenance

### Updating the Bot:
- **Railway**: Automatic on git push
- **Local**: `git pull && pip install -r requirements.txt`
- **VPS**: `git pull && pm2 restart proxy-whitelist-bot`

### Backup Your Data:
Your data is safely stored in JSONBin.io, but you can export it anytime:
```bash
curl -X GET "your_jsonbin_url_here" \
-H "X-Master-Key: your_jsonbin_api_key_here"
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- Create an [Issue](https://github.com/your-username/proxy-whitelist-bot/issues)
- Check [Railway Documentation](https://docs.railway.app/)
- Discord.py [Documentation](https://discordpy.readthedocs.io/)
- JSONBin.io [API Docs](https://jsonbin.io/api-reference)

---

**⭐ Don't forget to star this repository if you found it helpful!**

## 🚀 Quick Start Summary

1. **Set up Discord Bot** in Developer Portal
2. **Create JSONBin.io account** and get API credentials
3. **Deploy on Railway** with environment variables
4. **Invite Bot** to your server with proper permissions
5. **Start Managing** IP whitelists with slash commands!

Your proxy whitelist bot is now ready to use! 🎉
