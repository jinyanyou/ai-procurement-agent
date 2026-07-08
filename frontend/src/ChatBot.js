import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import ApprovalDashboard from './ApprovalDashboard';
import './ChatBot.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:3001/chat';

// Axios 인터셉터 설정
axios.interceptors.request.use((config) => {
  const token = sessionStorage.getItem('idToken');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
}, (error) => {
  return Promise.reject(error);
});

function ChatBot({ user, sessionToken, onLogout, isAdmin }) {
  // 세션 토큰을 sessionStorage에 저장
  useEffect(() => {
    if (sessionToken) {
      sessionStorage.setItem('idToken', sessionToken);
    }
  }, [sessionToken]);
  const [messages, setMessages] = useState([
    {
      sender: 'bot',
      text: `안녕하세요, ${user?.name || '고객'}님! 구매 담당 AI입니다. 😊\n\n무엇을 도와드릴까요?`,
      timestamp: new Date(),
      suggestions: [
        '재고 확인',
        '견적 비교',
        '발주 신청',
        '발주 내역'
      ]
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionId] = useState(() => `session-${Date.now()}`);
  const [currentPartId, setCurrentPartId] = useState(null);
  const [showDashboard, setShowDashboard] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async (messageText) => {
    let textToSend = messageText || input;
    if (!textToSend.trim() || loading) return;

    // 부품 ID 추출 및 저장
    const partIdMatch = textToSend.match(/ECAP-\d+|RES-\d+-\w+|IC-[\w]+|LED-[\w-]+|CONN-[\w-]+/i);
    if (partIdMatch) {
      setCurrentPartId(partIdMatch[0].toUpperCase());
    }

    // 부품 ID가 없고, 저장된 부품 ID가 있으며, 특정 키워드가 포함된 경우 자동 추가
    if (!partIdMatch && currentPartId) {
      const needsPartId = ['견적', '비교', '발주', '주문'].some(keyword => textToSend.includes(keyword));
      if (needsPartId) {
        textToSend = `${currentPartId} ${textToSend}`;
        console.log('[AUTO-COMPLETE] Added part ID:', currentPartId);
      }
    }

    const userMessage = {
      sender: 'user',
      text: messageText || input, // 원본 메시지 표시
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await axios.post(API_URL, {
        message: textToSend, // 부품 ID가 추가된 메시지 전송
        sessionId: sessionId,
        userId: user?.userId,
        userName: user?.name,
        userRole: user?.role,
        approvalPermission: user?.approvalPermission
      });

      // 응답에서도 부품 ID 추출 (AI가 언급한 경우)
      const replyText = response.data.reply;
      const replyPartIdMatch = replyText.match(/ECAP-\d+|RES-\d+-\w+|IC-[\w]+|LED-[\w-]+|CONN-[\w-]+/i);
      if (replyPartIdMatch && !currentPartId) {
        setCurrentPartId(replyPartIdMatch[0].toUpperCase());
        console.log('[FROM-RESPONSE] Extracted part ID:', replyPartIdMatch[0]);
      }

      // 응답에 따라 제안 버튼 생성
      let suggestions = [];

      if (replyText.includes('부품 ID를 말씀해주세요') || replyText.includes('어떤 부품')) {
        // 부품 ID 요청 시 -> 부품 ID 예시만
        suggestions = [
          'ECAP-2516',
          'RES-0805-10K',
          'IC-ATmega328P',
          'LED-5MM-RED',
          'CONN-USB-C'
        ];
      } else if (replyText.includes('재고') && replyText.includes('미달')) {
        // 재고 부족 시 -> 견적 비교 동작 (부품 ID 포함)
        suggestions = currentPartId
          ? [`${currentPartId} 견적 비교`, '다른 부품 확인']
          : ['견적 비교', '다른 부품 확인'];
      } else if (replyText.includes('견적') && replyText.includes('추천')) {
        // 견적 비교 완료 시 -> 발주 동작 (부품 ID 포함)
        const supplierMatch = replyText.match(/(대구전자|포항전자|경산부품상사)/);
        const supplier = supplierMatch ? supplierMatch[1] : '대구전자';
        suggestions = currentPartId
          ? [`${currentPartId} ${supplier}로 2000개 발주`, '다른 부품 확인']
          : ['발주 신청', '다른 부품 확인'];
      } else if (replyText.includes('무엇을 도와드릴까요')) {
        // 초기 메시지 시 -> 동작 버튼만
        suggestions = [
          '재고 확인',
          '견적 비교',
          '발주 신청',
          '발주 내역'
        ];
      } else if (replyText.includes('발주가 생성되었습니다')) {
        // 발주 완료 시
        suggestions = [
          '발주 내역 보여줘',
          '다른 부품 확인'
        ];
      }

      const botMessage = {
        sender: 'bot',
        text: response.data.reply,
        timestamp: new Date(),
        suggestions: suggestions
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Error:', error);
      const errorMessage = {
        sender: 'bot',
        text: '죄송합니다. 오류가 발생했습니다. 다시 시도해주세요.\n' + (error.response?.data?.message || error.message),
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const formatMessage = (text) => {
    // JSON 테이블 데이터인지 확인
    try {
      const data = JSON.parse(text);
      if (data.type === 'quotation_table') {
        return <QuotationTable data={data} />;
      } else if (data.type === 'inventory_table') {
        return <InventoryTable data={data} />;
      } else if (data.type === 'order_created_table') {
        return <OrderCreatedTable data={data} />;
      } else if (data.type === 'low_stock_table') {
        return <LowStockTable data={data} />;
      } else if (data.type === 'order_list_table') {
        return <OrderListTable data={data} />;
      }
    } catch (e) {
      // JSON이 아니면 일반 텍스트로 처리
    }

    return text.split('\n').map((line, i) => (
      <React.Fragment key={i}>
        {line}
        {i < text.split('\n').length - 1 && <br />}
      </React.Fragment>
    ));
  };

  const LowStockTable = ({ data }) => {
    return (
      <div className="quotation-table-container">
        <h3>⚠️ 재고 부족 부품 ({data.count}건)</h3>

        <table className="quotation-table">
          <thead>
            <tr>
              <th>부품명</th>
              <th>현재 재고</th>
              <th>안전 재고</th>
              <th>부족량</th>
              <th>위치</th>
              <th>예상 소진</th>
            </tr>
          </thead>
          <tbody>
            {data.items.map((item, index) => (
              <tr key={index} className="warning-row-list">
                <td className="supplier-name">
                  <button
                    className="part-link"
                    onClick={() => handleSend(`${item.partId} 재고`)}
                    disabled={loading}
                  >
                    {item.partName}
                  </button>
                </td>
                <td className="price">{item.currentQuantity.toLocaleString()}개</td>
                <td className="lead-time">{item.safetyStock.toLocaleString()}개</td>
                <td className="shortage-cell">{item.shortage.toLocaleString()}개</td>
                <td className="location">{item.location}</td>
                <td className="lead-time">{item.daysUntilEmpty}일 후</td>
              </tr>
            ))}
          </tbody>
        </table>

        <div className="warning-box">
          <strong>⚠️ 발주가 필요한 부품이 있습니다</strong>
          <p>부품명을 클릭하면 상세 재고 현황을 확인할 수 있습니다.</p>
        </div>
      </div>
    );
  };

  const InventoryTable = ({ data }) => {
    return (
      <div className="info-table-container">
        <h3>📦 {data.partName} 재고 현황</h3>

        <table className="info-table">
          <tbody>
            <tr className={data.shortage > 0 ? 'warning-row' : ''}>
              <th>현재 재고</th>
              <td>{data.currentQuantity.toLocaleString()}개</td>
            </tr>
            <tr>
              <th>안전 재고</th>
              <td>{data.safetyStock.toLocaleString()}개</td>
            </tr>
            {data.shortage > 0 && (
              <tr className="warning-row">
                <th>부족량</th>
                <td className="shortage">{data.shortage.toLocaleString()}개</td>
              </tr>
            )}
            <tr>
              <th>보관 위치</th>
              <td>{data.location}</td>
            </tr>
            <tr>
              <th>월 평균 사용량</th>
              <td>{data.monthlyUsage.toLocaleString()}개</td>
            </tr>
            <tr>
              <th>일 평균 사용량</th>
              <td>{data.dailyUsage.toLocaleString()}개</td>
            </tr>
            <tr>
              <th>예상 소진일</th>
              <td>{data.daysUntilEmpty}일 후</td>
            </tr>
            <tr>
              <th>단가</th>
              <td>{data.unitPrice.toLocaleString()}원</td>
            </tr>
          </tbody>
        </table>

        {data.needsOrder && (
          <div className="warning-box">
            <strong>⚠️ 안전재고 미달입니다!</strong>
            <p>발주가 필요합니다. 견적을 비교하시겠습니까?</p>
            <div className="suggestion-buttons">
              <button
                className="suggestion-btn"
                onClick={() => handleSend('견적 비교해줘')}
                disabled={loading}
              >
                견적 비교하기
              </button>
            </div>
          </div>
        )}

        {!data.needsOrder && (
          <div className="success-box">
            <strong>✅ 재고가 충분합니다.</strong>
          </div>
        )}
      </div>
    );
  };

  const OrderCreatedTable = ({ data }) => {
    return (
      <div className="info-table-container">
        <h3>✅ 발주가 생성되었습니다!</h3>

        <table className="info-table">
          <tbody>
            <tr>
              <th>발주번호</th>
              <td className="order-id">{data.orderId}</td>
            </tr>
            <tr>
              <th>부품</th>
              <td>{data.partId}</td>
            </tr>
            <tr>
              <th>공급사</th>
              <td>{data.supplierName}</td>
            </tr>
            <tr>
              <th>수량</th>
              <td>{data.quantity.toLocaleString()}개</td>
            </tr>
            <tr>
              <th>단가</th>
              <td>{data.pricePerUnit.toLocaleString()}원</td>
            </tr>
            <tr>
              <th>총액</th>
              <td className="total-amount">{data.totalAmount.toLocaleString()}원</td>
            </tr>
            <tr>
              <th>예상 납기일</th>
              <td>{data.deliveryDate}</td>
            </tr>
            <tr>
              <th>승인 상태</th>
              <td>
                <span className="status-badge pending">{data.statusText}</span>
              </td>
            </tr>
          </tbody>
        </table>

        <div className="info-box">
          <p>발주 내역은 시스템에 저장되었습니다.</p>
        </div>
      </div>
    );
  };

  const OrderListTable = ({ data }) => {
    const getStatusClass = (status) => {
      const map = {
        'PENDING_APPROVAL': 'pending',
        'APPROVED': 'approved',
        'REJECTED': 'rejected',
        'DELIVERED': 'delivered'
      };
      return map[status] || '';
    };

    const getStatusEmoji = (status) => {
      const map = {
        'PENDING_APPROVAL': '⏳',
        'APPROVED': '✅',
        'REJECTED': '❌',
        'DELIVERED': '📦'
      };
      return map[status] || '📝';
    };

    return (
      <div className="quotation-table-container">
        <h3>📋 발주 내역 ({data.count}건)</h3>

        <table className="quotation-table">
          <thead>
            <tr>
              <th>발주번호</th>
              <th>신청자</th>
              <th>부품</th>
              <th>공급사</th>
              <th>수량</th>
              <th>총액</th>
              <th>상태</th>
              <th>생성일</th>
            </tr>
          </thead>
          <tbody>
            {data.items.map((order, index) => (
              <tr key={index} className={order.status === 'PENDING_APPROVAL' ? 'warning-row-list' : ''}>
                <td className="supplier-name" style={{fontSize: '12px'}}>{order.orderId}</td>
                <td>{order.createdBy}</td>
                <td>
                  <button
                    className="part-link"
                    onClick={() => handleSend(`${order.partId} 재고`)}
                    disabled={loading}
                  >
                    {order.partId}
                  </button>
                </td>
                <td>{order.supplierName}</td>
                <td className="min-qty">{order.quantity.toLocaleString()}개</td>
                <td className="total">{order.totalAmount.toLocaleString()}원</td>
                <td>
                  <span className={`status-badge ${getStatusClass(order.status)}`}>
                    {getStatusEmoji(order.status)} {order.statusText}
                  </span>
                </td>
                <td>{order.createdAt}</td>
              </tr>
            ))}
          </tbody>
        </table>

        {data.count > data.showingCount && (
          <div className="info-box" style={{marginTop: '12px'}}>
            <p>※ 최근 {data.showingCount}건만 표시됩니다. (전체 {data.count}건)</p>
          </div>
        )}

        {data.pendingCount > 0 && (user?.role === 'admin' || user?.approvalPermission) && (
          <div className="warning-box" style={{marginTop: '12px'}}>
            <strong>⚠️ 승인 대기 중인 발주: {data.pendingCount}건</strong>
            <p>발주번호를 클릭하여 승인 또는 거부할 수 있습니다.</p>
            <div className="suggestion-buttons" style={{marginTop: '12px'}}>
              {data.items.filter(o => o.status === 'PENDING_APPROVAL').slice(0, 3).map((order, idx) => (
                <React.Fragment key={idx}>
                  <button
                    className="suggestion-btn"
                    onClick={() => handleSend(`${order.orderId} 승인`)}
                    disabled={loading}
                  >
                    {order.orderId.substring(0, 17)}... 승인
                  </button>
                  <button
                    className="suggestion-btn"
                    onClick={() => handleSend(`${order.orderId} 거부`)}
                    disabled={loading}
                  >
                    {order.orderId.substring(0, 17)}... 거부
                  </button>
                </React.Fragment>
              ))}
            </div>
          </div>
        )}
      </div>
    );
  };

  const QuotationTable = ({ data }) => {
    return (
      <div className="quotation-table-container">
        <h3>💰 {data.partId} 견적 비교</h3>

        <table className="quotation-table">
          <thead>
            <tr>
              <th>공급사</th>
              <th>단가</th>
              <th>리드타임</th>
              <th>최소주문</th>
              <th>총액</th>
            </tr>
          </thead>
          <tbody>
            {data.suppliers.map((supplier, index) => (
              <tr key={index} className={supplier.isRecommended ? 'recommended' : ''}>
                <td className="supplier-name">
                  {supplier.name}
                </td>
                <td className="price">{supplier.pricePerUnit.toLocaleString()}원</td>
                <td className="lead-time">{supplier.leadTimeDays}일</td>
                <td className="min-qty">{supplier.minOrderQty.toLocaleString()}개</td>
                <td className="total">{supplier.totalAmount.toLocaleString()}원</td>
              </tr>
            ))}
          </tbody>
        </table>

        <div className="recommendation">
          <strong>💡 추천: {data.recommendedName}</strong>
          <p>{data.recommendedReason}</p>
        </div>

        <div className="action-prompt">
          <p>발주를 진행하시겠습니까?</p>
          <div className="order-suggestions">
            <button
              className="suggestion-btn"
              onClick={() => handleSend(`${data.recommendedName}로 1000개 발주해줘`)}
              disabled={loading}
            >
              {data.recommendedName}로 1,000개 발주
            </button>
            <button
              className="suggestion-btn"
              onClick={() => handleSend(`${data.recommendedName}로 2000개 발주해줘`)}
              disabled={loading}
            >
              {data.recommendedName}로 2,000개 발주
            </button>
            <button
              className="suggestion-btn"
              onClick={() => handleSend(`${data.recommendedName}로 5000개 발주해줘`)}
              disabled={loading}
            >
              {data.recommendedName}로 5,000개 발주
            </button>
          </div>
        </div>
      </div>
    );
  };

  // 대시보드 표시 조건 (관리자는 제외)
  const canSeeDashboard = (user?.approvalPermission || user?.role === 'president' || user?.role === 'team_leader') && user?.role !== 'admin';

  if (showDashboard && canSeeDashboard) {
    return <ApprovalDashboard user={user} onClose={() => setShowDashboard(false)} />;
  }

  return (
    <div className="chatbot-container">
      <div className="chatbot-header">
        <div>
          <h1>🏭 부품 재고 지능형 발주 Agent</h1>
          <p>{user?.name}님 ({user?.department})</p>
        </div>
        <div className="header-buttons">
          {canSeeDashboard && (
            <button onClick={() => setShowDashboard(true)} className="dashboard-btn">
              📊 대시보드
            </button>
          )}
          {!isAdmin && (
            <button onClick={onLogout} className="logout-btn">
              🚪 로그아웃
            </button>
          )}
        </div>
      </div>

      <div className="messages-container">
        {messages.map((msg, index) => (
          <div key={index} className={`message ${msg.sender}`}>
            <div className="message-avatar">
              {msg.sender === 'bot' ? '🤖' : '👤'}
            </div>
            <div className="message-content">
              <div className="message-text">
                {formatMessage(msg.text)}
              </div>
              {msg.suggestions && msg.suggestions.length > 0 && (
                <div className="suggestion-buttons">
                  {msg.suggestions.map((suggestion, idx) => (
                    <button
                      key={idx}
                      className="suggestion-btn"
                      onClick={() => handleSend(suggestion)}
                      disabled={loading}
                    >
                      {suggestion}
                    </button>
                  ))}
                </div>
              )}
              <div className="message-time">
                {msg.timestamp.toLocaleTimeString('ko-KR', {
                  hour: '2-digit',
                  minute: '2-digit'
                })}
              </div>
            </div>
          </div>
        ))}
        {loading && (
          <div className="message bot">
            <div className="message-avatar">🤖</div>
            <div className="message-content">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="input-container">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="예: ECAP-2516 재고 확인해줘"
          disabled={loading}
          rows={1}
        />
        <button onClick={handleSend} disabled={loading || !input.trim()}>
          {loading ? '전송 중...' : '전송'}
        </button>
      </div>
    </div>
  );
}

export default ChatBot;
