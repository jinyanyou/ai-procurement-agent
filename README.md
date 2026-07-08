# 🤖 AI Procurement Agent

> AI-powered intelligent procurement and inventory management system built with AWS Bedrock Claude, React, and serverless architecture.

[![AWS](https://img.shields.io/badge/AWS-Serverless-orange)](https://aws.amazon.com/)
[![Bedrock](https://img.shields.io/badge/Bedrock-Claude_Sonnet_4-blue)](https://aws.amazon.com/bedrock/)
[![React](https://img.shields.io/badge/React-18.3.1-61DAFB?logo=react)](https://react.dev/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python)](https://www.python.org/)

📖 **[한국어 문서 보기 (Korean)](README_KR.md)**

## 📖 Overview

An intelligent chatbot system that automates the entire procurement process from inventory checking to order approval. Using natural language processing powered by Amazon Bedrock Claude, users can manage inventory, compare quotations, create orders, and handle approvals through a conversational interface.

### 🎯 Key Features

- **🔐 Enterprise Authentication**: AWS Cognito integration with JWT tokens and RBAC
- **💬 Natural Language Interface**: Chat with AI to manage inventory and orders
- **🤖 AI-Powered Recommendations**: Smart supplier suggestions based on price, lead time, and quality
- **📊 Role-Based Dashboards**: Customized views for users, team leaders, executives, and admins
- **📈 Real-Time Activity Logs**: Complete audit trail of all actions
- **⚡ Serverless Architecture**: Fully managed AWS services for scalability

### ✨ Core Capabilities

| Feature | Description |
|---------|-------------|
| 📦 Inventory Check | Real-time inventory status with safety stock alerts |
| 💰 Quotation Comparison | AI-powered supplier comparison and recommendations |
| 📝 Order Creation | One-click order placement with automatic validation |
| ✅ Approval Workflow | Multi-level approval process based on order amount |
| 📋 Order Management | Complete order history with status tracking |
| 🔔 Low Stock Alerts | Automatic alerts for items below safety stock |

---

## 🏗️ Architecture

### System Architecture Diagram

![Architecture Diagram](다이어그램/agent.drawio.png)

### Architecture Overview

```
┌─────────────┐
│   Users     │
└──────┬──────┘
       │
       ↓
┌─────────────────────────────────┐
│  CloudFront + S3 (React App)    │
└────────────┬────────────────────┘
             │
             ↓
┌─────────────────────────────────┐
│  Amazon Cognito (Auth)          │
└────────────┬────────────────────┘
             │
             ↓
┌─────────────────────────────────┐
│  API Gateway + Authorizer       │
└────────────┬────────────────────┘
             │
             ↓
┌─────────────────────────────────┐
│  AWS Lambda (Python 3.12)       │
│  ├─ Chat Handler                │
│  ├─ Inventory Check             │
│  ├─ Quotation Compare           │
│  ├─ Order Management            │
│  └─ Approval Handler            │
└────────────┬────────────────────┘
             │
      ┌──────┴──────┐
      ↓             ↓
┌──────────┐  ┌──────────────┐
│ DynamoDB │  │ Bedrock      │
│ Tables   │  │ Claude       │
│ (6개)    │  │ Sonnet 4     │
└──────────┘  └──────────────┘
```

---

## 🛠️ Tech Stack

### Frontend
- **React** 18.3.1 - UI framework
- **AWS Amplify** - Cognito authentication
- **Axios** - HTTP client
- **CSS3** - Responsive design

### Backend
- **AWS Lambda** - Serverless compute (Python 3.12)
- **LangChain** 0.3.14 - AI orchestration
- **Amazon Bedrock** - Claude Sonnet 4 for NLP
- **Amazon DynamoDB** - NoSQL database (6 tables)

### Infrastructure
- **Amazon S3** - Static website hosting
- **Amazon CloudFront** - CDN
- **Amazon API Gateway** - REST API with Cognito Authorizer
- **Amazon Cognito** - User authentication and authorization

---

## 🚀 Getting Started

### Prerequisites

- Node.js 18+
- Python 3.12+
- AWS Account
- AWS CLI configured

### Environment Setup

1. **Clone the repository**
```bash
git clone https://github.com/jinyanyou/ai-procurement-agent.git
cd ai-procurement-agent
```

2. **Frontend Setup**
```bash
cd frontend
npm install
```

3. **Configure AWS Settings**

Create `frontend/src/aws-config.js`:
```javascript
const awsConfig = {
  Auth: {
    Cognito: {
      userPoolId: 'YOUR_USER_POOL_ID',
      userPoolClientId: 'YOUR_CLIENT_ID',
      loginWith: {
        username: true,
      },
    }
  }
};
export default awsConfig;
```

Create `frontend/.env`:
```
REACT_APP_API_URL=https://YOUR_API_GATEWAY_URL/prod/chat
```

4. **Run Development Server**
```bash
npm start
```

### AWS Deployment

Detailed deployment instructions are available in `개발가이드.md` (Korean).

**Required AWS Resources:**
- Cognito User Pool with custom attributes
- API Gateway with Cognito Authorizer
- Lambda Functions (8 functions)
- DynamoDB Tables (6 tables)
- S3 Bucket for hosting
- CloudFront Distribution

---

## 👥 User Roles & Permissions

| Role | Permissions |
|------|-------------|
| 👤 User | Inventory check, Order creation |
| 👨‍💼 Team Leader | + Order approval/rejection |
| 🎩 Executive | + All orders visibility |
| 👑 Admin | + Activity logs, Full management |

---

## 📸 Screenshots

### Chat Interface
Natural language interaction for inventory management:
- Check inventory status
- Compare supplier quotations
- Create orders with AI recommendations

### Admin Dashboard
- Real-time order management
- Activity log monitoring
- Approval workflow tracking

### Approval Dashboard
Role-based dashboard for team leaders and executives with order approval capabilities.

---

## 🔒 Security Features

- ✅ **JWT Token Authentication**: Secure token-based auth with Cognito
- ✅ **Password Hashing**: Automatic bcrypt hashing via Cognito
- ✅ **API Gateway Authorizer**: Token validation at API layer
- ✅ **Role-Based Access Control**: Granular permissions by user role
- ✅ **Session Management**: Automatic token refresh
- ✅ **HTTPS**: All communication encrypted via CloudFront

---

## 📊 Database Schema

### DynamoDB Tables

1. **procurement-inventory** - Inventory management
2. **procurement-suppliers** - Supplier information
3. **procurement-orders** - Order records
4. **procurement-sessions** - Session memory
5. **procurement-activity-logs** - Activity audit trail
6. **Cognito User Pool** - User authentication (replaces users table)

---

## 🎯 Key Implementation Details

### AI Integration
- **Model**: Amazon Bedrock Claude Sonnet 4
- **Framework**: LangChain for orchestration
- **Intent Recognition**: NLP-based user intent analysis
- **Context Management**: Session-based conversation memory

### Authentication Flow
```
1. User login → Cognito validates credentials
2. Cognito issues JWT token (ID Token)
3. Frontend stores token in sessionStorage
4. API requests include Authorization header
5. API Gateway validates token via Authorizer
6. Lambda receives verified user claims
```

### Time Zone
All timestamps are stored and displayed in **KST (Korea Standard Time, UTC+9)**.

---

## 📁 Project Structure

```
ai-procurement-agent/
├── frontend/                # React application
│   ├── src/
│   │   ├── App.js          # Main app with tab management
│   │   ├── Login.js        # Cognito authentication
│   │   ├── ChatBot.js      # Chat interface
│   │   ├── AdminDashboard.js
│   │   └── ApprovalDashboard.js
│   └── build/              # Production build
│
├── backend/
│   ├── lambda/             # Lambda functions
│   │   ├── chat_handler_direct.py
│   │   └── tools/          # Individual tool functions
│   └── dynamodb/           # DynamoDB scripts
│
├── 다이어그램/              # Architecture diagrams
└── *.md                    # Documentation
```

---

## 📝 Documentation

- **[README_KR.md](README_KR.md)** - Korean documentation (한국어 문서)
- **[docs/README.md](docs/README.md)** - Documentation index
- **[docs/PROJECT_DOCUMENTATION.md](docs/PROJECT_DOCUMENTATION.md)** - Complete system documentation
- **[docs/COGNITO_SETUP.md](docs/COGNITO_SETUP.md)** - Cognito integration guide
- **[docs/개발가이드.md](docs/개발가이드.md)** - Development guide (Korean)
- **[docs/실행가이드.md](docs/실행가이드.md)** - Execution guide (Korean)

---

## 🔮 Future Enhancements

### Priority High
- [ ] Automatic token refresh with Refresh Token
- [ ] Password reset functionality
- [ ] Email/SMS notifications
- [ ] Order cancellation

### Priority Medium
- [ ] Cognito User Groups
- [ ] Admin user management UI
- [ ] Dashboard charts and analytics
- [ ] Excel export

### Priority Low
- [ ] Multi-factor authentication (MFA)
- [ ] Social login (Google, Microsoft)
- [ ] Voice interface
- [ ] Mobile app

---

## 📊 Project Stats

- **Development Time**: 2 days
- **Lambda Functions**: 8
- **DynamoDB Tables**: 6
- **Features Implemented**: 12+
- **Lines of Code**: ~5,000+

---

## ⚠️ Important Notes

### AWS Resource Management
- This project uses AWS services that may incur costs
- The demo deployment URL may become inactive if AWS resources are deleted
- Cognito User Pool IDs and API Gateway endpoints in the code are for reference only

### Security Considerations
- Never commit AWS credentials or secrets to Git
- Rotate Cognito App Client secrets regularly
- Review IAM policies for least privilege access
- Enable CloudWatch logging for monitoring

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

## 📄 License

This project is for educational and demonstration purposes.

---

## 👤 Author

**Team 7** - AWS AI/ML Project

---

## 🙏 Acknowledgments

- Amazon Bedrock and Claude for AI capabilities
- AWS serverless services for infrastructure
- LangChain for AI orchestration framework

---

## 📧 Contact

For questions or feedback, please open an issue on GitHub.

---

**⚡ Built with AWS Bedrock Claude Sonnet 4 and ❤️**
