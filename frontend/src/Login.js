import React, { useState } from 'react';
import { signIn, fetchAuthSession } from 'aws-amplify/auth';
import './Login.css';

function Login({ onLogin }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const { isSignedIn, nextStep } = await signIn({ username, password });

      if (isSignedIn) {
        const session = await fetchAuthSession();
        const idToken = session.tokens?.idToken?.toString();
        const userAttributes = session.tokens?.idToken?.payload;

        const userData = {
          userId: username,
          name: userAttributes?.name || username,
          email: userAttributes?.email,
          role: userAttributes?.['custom:role'] || 'user',
          department: userAttributes?.['custom:department'] || '구매팀',
          approvalPermission: userAttributes?.['custom:approvalPermission'] === 'true'
        };

        console.log('🔐 Login - User Attributes:', userAttributes);
        console.log('🔐 Login - User Data:', userData);
        console.log('🔐 Login - Role:', userData.role);

        onLogin(userData, idToken);
      } else {
        setError('로그인에 실패했습니다: ' + nextStep);
      }
    } catch (err) {
      console.error('Login error:', err);
      if (err.name === 'NotAuthorizedException') {
        setError('아이디 또는 비밀번호가 올바르지 않습니다');
      } else if (err.name === 'UserNotFoundException') {
        setError('존재하지 않는 사용자입니다');
      } else {
        setError('로그인에 실패했습니다: ' + err.message);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleDemoLogin = (demoUsername, demoPassword) => {
    setUsername(demoUsername);
    setPassword(demoPassword);
  };

  return (
    <div className="login-container">
      <div className="login-box">
        <div className="login-header">
          <h1>🏭 부품 재고 지능형 발주 Agent</h1>
          <p>로그인하여 시작하세요</p>
        </div>

        <form onSubmit={handleSubmit} className="login-form">
          <div className="form-group">
            <label htmlFor="username">아이디</label>
            <input
              type="text"
              id="username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="아이디를 입력하세요"
              disabled={loading}
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">비밀번호</label>
            <input
              type="password"
              id="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="비밀번호를 입력하세요"
              disabled={loading}
              required
            />
          </div>

          {error && <div className="error-message">{error}</div>}

          <button type="submit" className="login-button" disabled={loading}>
            {loading ? '로그인 중...' : '로그인'}
          </button>
        </form>

        <div className="demo-accounts">
          <p className="demo-title">데모 계정</p>
          <div className="demo-buttons">
            <button
              type="button"
              className="demo-btn"
              onClick={() => handleDemoLogin('lee', 'leeuser123')}
              disabled={loading}
            >
              👤 이대리 (일반)
            </button>
            <button
              type="button"
              className="demo-btn"
              onClick={() => handleDemoLogin('kim', 'kimteam123')}
              disabled={loading}
            >
              👨‍💼 김팀장 (팀장)
            </button>
            <button
              type="button"
              className="demo-btn admin"
              onClick={() => handleDemoLogin('president', 'president123')}
              disabled={loading}
            >
              🎩 사장
            </button>
            <button
              type="button"
              className="demo-btn admin"
              onClick={() => handleDemoLogin('admin', 'admin123')}
              disabled={loading}
            >
              👑 관리자
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Login;
