import React, { useState, useEffect } from 'react';
import { Amplify } from 'aws-amplify';
import { getCurrentUser, fetchAuthSession } from 'aws-amplify/auth';
import awsConfig from './aws-config';
import Login from './Login';
import ChatBot from './ChatBot';
import AdminDashboard from './AdminDashboard';
import './App.css';

Amplify.configure(awsConfig);

function App() {
  const [user, setUser] = useState(null);
  const [sessionToken, setSessionToken] = useState(null);
  const [activeTab, setActiveTab] = useState(() => {
    // localStorage에서 마지막 탭 상태 복원
    return localStorage.getItem('adminActiveTab') || 'logs';
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    checkAuthState();
  }, []);

  const checkAuthState = async () => {
    try {
      const currentUser = await getCurrentUser();
      const session = await fetchAuthSession();
      const idToken = session.tokens?.idToken?.toString();
      const userAttributes = session.tokens?.idToken?.payload;

      const userData = {
        userId: currentUser.username,
        name: userAttributes?.name || currentUser.username,
        email: userAttributes?.email,
        role: userAttributes?.['custom:role'] || 'user',
        department: userAttributes?.['custom:department'] || '구매팀',
        approvalPermission: userAttributes?.['custom:approvalPermission'] === 'true'
      };

      console.log('🔍 Auto-login User Data:', userData);
      console.log('🔑 Role from token:', userData.role);

      setUser(userData);
      setSessionToken(idToken);
    } catch (error) {
      console.log('Not authenticated');
    } finally {
      setLoading(false);
    }
  };

  const handleLogin = (userData, token) => {
    setUser(userData);
    setSessionToken(token);
  };

  const handleLogout = async () => {
    try {
      const { signOut } = await import('aws-amplify/auth');
      await signOut();
    } catch (error) {
      console.error('Logout error:', error);
    }
    setUser(null);
    setSessionToken(null);
    setActiveTab('logs');
    localStorage.removeItem('adminActiveTab'); // 로그아웃 시 탭 상태 초기화
  };

  // activeTab 변경 시 localStorage에 저장
  const handleTabChange = (tab) => {
    setActiveTab(tab);
    localStorage.setItem('adminActiveTab', tab);
  };

  if (loading) {
    return (
      <div className="App" style={{display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh'}}>
        <div>로딩 중...</div>
      </div>
    );
  }

  // 로그인하지 않은 경우
  if (!user) {
    return (
      <div className="App">
        <Login onLogin={handleLogin} />
      </div>
    );
  }

  // 로그인 후 (관리자는 탭 전환 가능)
  return (
    <div className="App">
      {user.role === 'admin' ? (
        // 관리자: 채팅과 로그를 탭으로 전환
        <div className="admin-container">
          <div className="admin-tabs">
            <button
              className={`tab-btn ${activeTab === 'logs' ? 'active' : ''}`}
              onClick={() => handleTabChange('logs')}
            >
              📊 활동 로그
            </button>
            <button
              className={`tab-btn ${activeTab === 'chat' ? 'active' : ''}`}
              onClick={() => handleTabChange('chat')}
            >
              💬 채팅
            </button>
            <div className="admin-tab-info">
              <span className="admin-user-info">{user.name}님 ({user.department})</span>
              <button onClick={handleLogout} className="admin-logout-btn">
                🚪 로그아웃
              </button>
            </div>
          </div>
          {activeTab === 'chat' ? (
            <ChatBot
              user={user}
              sessionToken={sessionToken}
              onLogout={handleLogout}
              isAdmin={true}
            />
          ) : (
            <AdminDashboard user={user} onLogout={handleLogout} />
          )}
        </div>
      ) : (
        // 일반 사용자: 채팅만
        <ChatBot
          user={user}
          sessionToken={sessionToken}
          onLogout={handleLogout}
          isAdmin={false}
        />
      )}
    </div>
  );
}

export default App;
