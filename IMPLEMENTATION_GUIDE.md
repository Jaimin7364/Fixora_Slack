# 🚀 Person 3: Slack Bot Implementation Guide

## ✅ Complete Step-by-Step Checklist

---

## 📅 Day 1-2: Slack App Configuration

### Step 1: Create Slack App (15 minutes)

1. **Go to** https://api.slack.com/apps
2. **Click** "Create New App" → "From scratch"
3. **Enter**:
   - App Name: `Fixora IT Support`
   - Pick workspace: [Your Workspace]
4. **Click** "Create App"

✅ **Checkpoint**: You should see your app dashboard

---

### Step 2: Configure OAuth & Permissions (10 minutes)

1. **Navigate to** "OAuth & Permissions" in sidebar
2. **Scroll to** "Bot Token Scopes"
3. **Add these scopes** (click "Add an OAuth Scope"):
   - `app_mentions:read` - Read messages that mention @bot
   - `chat:write` - Send messages
   - `commands` - Add slash commands
   - `im:history` - View DM message history
   - `im:read` - View DM info
   - `im:write` - Send DMs
   - `users:read` - View user info

4. **Scroll to top** → Click "Install to Workspace"
5. **Click** "Allow"
6. **Copy** the "Bot User OAuth Token" (starts with `xoxb-`)
   - Save this - you'll need it for `.env`

✅ **Checkpoint**: Token saved (looks like `xoxb-xxxx-xxxx-xxxx`)

---

### Step 3: Enable Socket Mode (Recommended) (5 minutes)

1. **Navigate to** "Socket Mode" in sidebar
2. **Toggle** "Enable Socket Mode" → ON
3. **Click** "Generate" to create App-Level Token
4. **Name it**: `Fixora Bot Token`
5. **Copy** the token (starts with `xapp-`)
   - Save this for `.env`

✅ **Checkpoint**: App-Level Token saved

---

### Step 4: Configure Event Subscriptions (5 minutes)

1. **Navigate to** "Event Subscriptions"
2. **Toggle** "Enable Events" → ON
3. **Scroll to** "Subscribe to bot events"
4. **Add these events**:
   - `app_mention` - Bot is mentioned
   - `message.im` - DM received

✅ **Checkpoint**: Events configured (Request URL will auto-configure with Socket Mode)

---

### Step 5: Create Slash Commands (10 minutes)

1. **Navigate to** "Slash Commands"
2. **Click** "Create New Command"

**Command 1: /ticket**
- Command: `/ticket`
- Request URL: Leave blank (Socket Mode handles this)
- Short Description: `Create new support ticket`
- Usage Hint: `[description]`
- Click "Save"

**Command 2: /status**
- Command: `/status`
- Request URL: Leave blank
- Short Description: `Check ticket status`
- Usage Hint: `[ticket_number]`
- Click "Save"

**Command 3: /mytickets**
- Command: `/mytickets`
- Request URL: Leave blank
- Short Description: `View your tickets`
- Click "Save"

**Command 4: /kb**
- Command: `/kb`
- Request URL: Leave blank
- Short Description: `Search knowledge base`
- Usage Hint: `[search query]`
- Click "Save"

✅ **Checkpoint**: All 4 commands created

---

### Step 6: Get Signing Secret (2 minutes)

1. **Navigate to** "Basic Information"
2. **Scroll to** "App Credentials"
3. **Copy** "Signing Secret"
   - Save this for `.env`

✅ **Checkpoint**: You have 3 tokens saved:
- Bot Token (`xoxb-...`)
- App Token (`xapp-...`)
- Signing Secret

---

## 📅 Day 2-3: Local Development Setup

### Step 7: Verify Project Structure (2 minutes)

Your project should look like:
```
fixora-slack-bot/
├── app.py
├── handlers/
│   ├── __init__.py
│   ├── ticket_handlers.py
│   ├── status_handlers.py
│   └── kb_handlers.py
├── services/
│   ├── __init__.py
│   └── api_client.py
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

✅ **Checkpoint**: All files exist

---

### Step 8: Configure Environment Variables (5 minutes)

1. **Open** `.env` file
2. **Replace** with your actual tokens:

```env
SLACK_BOT_TOKEN=xoxb-your-actual-token-here
SLACK_SIGNING_SECRET=your-actual-signing-secret-here
SLACK_APP_TOKEN=xapp-your-actual-app-token-here
BACKEND_API_URL=http://localhost:8000/api/v1
PORT=3000
```

⚠️ **Important**: Never commit `.env` to Git!

✅ **Checkpoint**: `.env` configured with real tokens

---

### Step 9: Install Dependencies (5 minutes)

```bash
# Make sure you're in the project directory
cd C:\Users\sutha\OneDrive\Desktop\Fixora\Fixora_Backend\fixora-slack-bot

# Activate virtual environment (if not already active)
.\venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

✅ **Checkpoint**: No errors during installation

---

### Step 10: Test Connection (5 minutes)

```bash
# Run the bot
python app.py
```

**Expected Output**:
```
🚀 Starting Fixora Slack Bot in Socket Mode...
⚡️ Bolt app is running!
```

✅ **Checkpoint**: Bot starts without errors

---

## 📅 Day 3-5: Testing & Integration

### Step 11: Test Slash Commands (20 minutes)

**In Slack:**

#### Test 1: Create Ticket
```
/ticket My laptop won't start
```
**Expected**: Bot sends DM with ticket details and action buttons

#### Test 2: Check Status
```
/status TKT-2026-0001
```
**Expected**: Shows ticket status information

#### Test 3: View My Tickets
```
/mytickets
```
**Expected**: Lists your tickets with View buttons

#### Test 4: Search Knowledge Base
```
/kb printer setup
```
**Expected**: Shows KB articles matching "printer setup"

✅ **Checkpoint**: All commands work

---

### Step 12: Test Interactive Features (15 minutes)

1. **Create ticket** with `/ticket Test issue`
2. **Click** "View Details" button
   - Modal should open with full ticket info
3. **Click** "Cancel Ticket" button
   - Message should update to show cancellation

✅ **Checkpoint**: Buttons work correctly

---

### Step 13: Test App Mention (5 minutes)

1. **In Slack**, mention the bot:
```
@Fixora IT Support My printer is jammed
```
2. **Expected**: Bot creates ticket and replies in thread

✅ **Checkpoint**: Mentions work

---

## 📅 Day 5-7: Backend Integration

### Step 14: Coordinate with Person 1 (Backend Developer)

**Ask Person 1 to confirm these endpoints exist:**

- `POST /api/v1/tickets/` - Create ticket
- `GET /api/v1/tickets/{id}` - Get ticket
- `GET /api/v1/tickets/` - List tickets
- `PATCH /api/v1/tickets/{id}/status` - Update status
- `GET /api/v1/kb/search` - Search KB
- `POST /api/v1/users/` - Create user
- `GET /api/v1/users/slack/{slack_id}` - Get user by Slack ID

✅ **Checkpoint**: All endpoints confirmed

---

### Step 15: Update Backend API URL (2 minutes)

**If backend is running:**
```env
BACKEND_API_URL=http://localhost:8000/api/v1
```

**If backend is deployed:**
```env
BACKEND_API_URL=https://api.fixora.com/api/v1
```

✅ **Checkpoint**: Bot connects to backend

---

### Step 16: End-to-End Testing (30 minutes)

**Complete Workflow Test:**

1. Create ticket in Slack → Verify in database
2. Person 1 updates ticket status → You receive notification
3. Check ticket status → Shows updated info
4. Search KB → Returns actual articles

✅ **Checkpoint**: Full workflow works

---

## 📅 Day 7: Polish & Deployment

### Step 17: Error Handling Test (15 minutes)

**Test error scenarios:**

1. Backend is down → User sees friendly error
2. Invalid ticket number → Clear error message
3. Empty search → Helpful message
4. Network timeout → Graceful handling

✅ **Checkpoint**: All errors handled gracefully

---

### Step 18: Add Logging (10 minutes)

Logging is already configured in the code. **Verify it works:**

```bash
python app.py
```

Check logs show:
- Command received
- API calls
- Errors (if any)

✅ **Checkpoint**: Logs are clear and helpful

---

### Step 19: Create Git Repository (10 minutes)

```bash
# Initialize git (if not done)
git init

# Add files
git add .

# Commit
git commit -m "feat: Initial Slack bot implementation"

# Create GitHub repo and push
git remote add origin https://github.com/YourUsername/fixora-slack-bot.git
git branch -M main
git push -u origin main
```

✅ **Checkpoint**: Code on GitHub

---

### Step 20: Documentation (15 minutes)

**Update README.md with:**
- Setup instructions (already done)
- Your specific configuration
- Testing results
- Known issues

✅ **Checkpoint**: README is complete

---

## 🎯 Optional Enhancements (If Time Permits)

### Enhancement 1: Rich Notifications
- Send notification when ticket is assigned
- Alert when ticket needs user action

### Enhancement 2: Quick Actions
- Add "Add Comment" button
- Add "Mark as Resolved" for users

### Enhancement 3: Analytics
- Track command usage
- Monitor response times

---

## 🐛 Common Issues & Solutions

### Issue 1: "Token is invalid"
**Solution**: Regenerate token in Slack App settings, update `.env`

### Issue 2: Bot doesn't respond to commands
**Solution**: 
- Check Socket Mode is enabled
- Verify App Token is correct
- Restart bot

### Issue 3: "Module not found" error
**Solution**:
```bash
pip install -r requirements.txt
```

### Issue 4: Backend connection failed
**Solution**:
- Verify backend is running on correct port
- Check `BACKEND_API_URL` in `.env`
- Test backend endpoint with curl:
```bash
curl http://localhost:8000/api/v1/tickets/
```

### Issue 5: Slash commands not showing
**Solution**:
- Reinstall app to workspace
- Check slash commands are created in Slack App settings

---

## 📋 Daily Checklist

### Day 1:
- [ ] Create Slack app
- [ ] Configure OAuth scopes
- [ ] Enable Socket Mode
- [ ] Get all tokens

### Day 2:
- [ ] Setup project structure
- [ ] Configure environment
- [ ] Install dependencies
- [ ] Test connection

### Day 3:
- [ ] Test all slash commands
- [ ] Test interactive buttons
- [ ] Test app mentions

### Day 4:
- [ ] Integrate with backend
- [ ] End-to-end testing
- [ ] Fix any bugs

### Day 5:
- [ ] Error handling
- [ ] Documentation
- [ ] Git repository

---

## 🤝 Team Coordination

### Daily Standup Questions:
1. What did I complete yesterday?
2. What will I work on today?
3. Any blockers?

### Sync with Person 1 (Backend):
- **Week 1**: Get API endpoints list
- **Week 2**: Test integration
- **Week 3**: Handle edge cases

### Sync with Person 2 (n8n):
- Coordinate AI classification results
- Test webhook integration

---

## 📊 Definition of Done

Your Slack Bot is complete when:

- [ ] All 4 slash commands work (`/ticket`, `/status`, `/mytickets`, `/kb`)
- [ ] Interactive buttons functional
- [ ] App mentions create tickets
- [ ] Error messages are user-friendly
- [ ] Integrates with backend API
- [ ] Code is on GitHub
- [ ] README is complete
- [ ] Tests pass
- [ ] No critical bugs

---

## 🎉 Success Metrics

**Your bot is successful if:**
- ✅ Users can create tickets in < 10 seconds
- ✅ All commands respond within 3 seconds
- ✅ Error rate < 1%
- ✅ Users find it intuitive

---

## 📞 Get Help

**If stuck:**
1. Check logs: `python app.py` output
2. Review Slack API docs: https://api.slack.com
3. Ask team in Slack channel
4. Create GitHub issue

**Contact:**
- Team Lead: Jaimin Raval
- Backend Dev (Person 1): For API questions
- Your GitHub: [Link to your repo]

---

## 🚀 Next Steps After Completion

1. **Demo to team** - Show all features working
2. **User testing** - Get feedback from 2-3 users
3. **Monitor usage** - Watch for errors
4. **Iterate** - Add requested features

---

**Good luck! You got this! 🎯**
