import React, { useState, useEffect } from 'react';
import './AdminDashboard.css';

const API_URL = process.env.REACT_APP_API_URL?.replace('/chat', '') || 'http://localhost:3001';

function AdminDashboard({ user, onLogout }) {
  const [activeTab, setActiveTab] = useState(() => {
    // localStorage에서 마지막 대시보드 탭 상태 복원
    return localStorage.getItem('dashboardActiveTab') || 'orders';
  });
  const [logs, setLogs] = useState([]);
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('ALL');
  const [orderFilter, setOrderFilter] = useState('ALL'); // 'ALL', 'PENDING_APPROVAL', 'APPROVED', 'REJECTED'

  useEffect(() => {
    if (activeTab === 'logs') {
      loadLogs();
    } else if (activeTab === 'orders') {
      loadOrders();
    }
  }, [activeTab]);

  // activeTab 변경 시 localStorage에 저장
  const handleTabChange = (tab) => {
    setActiveTab(tab);
    localStorage.setItem('dashboardActiveTab', tab);
  };

  const loadOrders = async () => {
    setLoading(true);
    try {
      const token = sessionStorage.getItem('idToken');
      // 채팅 API를 통해 발주 내역 조회
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': token ? `Bearer ${token}` : '',
        },
        body: JSON.stringify({
          message: '발주 내역',
          sessionId: `admin-dashboard-${Date.now()}`,
          userId: user.userId,
          userName: user.name,
          userRole: user.role,
          approvalPermission: user.approvalPermission || user.role === 'admin'
        }),
      });

      const data = await response.json();
      console.log('API Response:', data);
      if (data.reply) {
        console.log('Reply received:', data.reply.substring(0, 200));
        try {
          const tableData = JSON.parse(data.reply);
          console.log('Parsed table data:', tableData);
          if (tableData.type === 'order_list_table' && tableData.items) {
            console.log('Setting orders:', tableData.items.length, 'items');
            setOrders(tableData.items);
          } else {
            console.warn('Invalid table data type or no items:', tableData);
          }
        } catch (e) {
          console.error('Failed to parse order data:', e);
          console.error('Reply was:', data.reply);
        }
      } else {
        console.warn('No reply in response');
      }
    } catch (err) {
      console.error('Failed to load orders:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadLogs = async () => {
    setLoading(true);
    try {
      const token = sessionStorage.getItem('idToken');
      const response = await fetch(`${API_URL}/logs`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': token ? `Bearer ${token}` : '',
        },
        body: JSON.stringify({
          userId: user.userId,
          userRole: user.role,
          limit: 50
        }),
      });

      const data = await response.json();
      if (data.logs) {
        setLogs(data.logs);
      }
    } catch (err) {
      console.error('Failed to load logs:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleApproveOrder = async (orderId) => {
    if (!window.confirm('이 발주를 승인하시겠습니까?')) return;

    try {
      const token = sessionStorage.getItem('idToken');
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': token ? `Bearer ${token}` : '',
        },
        body: JSON.stringify({
          message: `${orderId} 승인`,
          sessionId: `admin-${Date.now()}`,
          userId: user.userId,
          userName: user.name,
          userRole: user.role,
          approvalPermission: true
        }),
      });

      if (response.ok) {
        alert('발주가 승인되었습니다.');
        loadOrders();
      }
    } catch (err) {
      console.error('Failed to approve order:', err);
      alert('승인 처리 중 오류가 발생했습니다.');
    }
  };

  const handleRejectOrder = async (orderId) => {
    const reason = window.prompt('거부 사유를 입력하세요 (선택):');
    if (reason === null) return; // 취소

    try {
      const token = sessionStorage.getItem('idToken');
      const message = reason
        ? `${orderId} 거부 사유: ${reason}`
        : `${orderId} 거부`;

      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': token ? `Bearer ${token}` : '',
        },
        body: JSON.stringify({
          message,
          sessionId: `admin-${Date.now()}`,
          userId: user.userId,
          userName: user.name,
          userRole: user.role,
          approvalPermission: true
        }),
      });

      if (response.ok) {
        alert('발주가 거부되었습니다.');
        loadOrders();
      }
    } catch (err) {
      console.error('Failed to reject order:', err);
      alert('거부 처리 중 오류가 발생했습니다.');
    }
  };

  const filteredLogs = filter === 'ALL'
    ? logs
    : logs.filter(log => log.action === filter);

  const getActionBadge = (action) => {
    const badges = {
      'LOGIN_SUCCESS': { emoji: '🔐', text: '로그인', color: '#10b981' },
      'LOGIN_FAILED': { emoji: '❌', text: '로그인 실패', color: '#ef4444' },
      'INVENTORY_CHECK': { emoji: '📦', text: '재고 조회', color: '#3b82f6' },
      'QUOTATION_COMPARE': { emoji: '💰', text: '견적 비교', color: '#f59e0b' },
      'ORDER_CREATE': { emoji: '📝', text: '발주 생성', color: '#8b5cf6' },
      'ORDER_LIST': { emoji: '📋', text: '발주 내역', color: '#6366f1' }
    };

    const badge = badges[action] || { emoji: '📌', text: action, color: '#6b7280' };

    return (
      <span className="action-badge" style={{ backgroundColor: badge.color + '20', color: badge.color }}>
        {badge.emoji} {badge.text}
      </span>
    );
  };

  const formatTime = (timestamp) => {
    const date = new Date(timestamp);
    return date.toLocaleString('ko-KR', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      timeZone: 'Asia/Seoul'
    });
  };

  const getStatusBadge = (status) => {
    const badges = {
      'PENDING_APPROVAL': { emoji: '⏳', text: '승인 대기', color: '#f59e0b' },
      'APPROVED': { emoji: '✅', text: '승인됨', color: '#10b981' },
      'REJECTED': { emoji: '❌', text: '거부됨', color: '#ef4444' },
      'DELIVERED': { emoji: '📦', text: '배송완료', color: '#3b82f6' }
    };
    const badge = badges[status] || { emoji: '📝', text: status, color: '#6b7280' };
    return (
      <span className="action-badge" style={{ backgroundColor: badge.color + '20', color: badge.color }}>
        {badge.emoji} {badge.text}
      </span>
    );
  };

  const pendingOrders = orders.filter(o => o.status === 'PENDING_APPROVAL');
  const approvedOrders = orders.filter(o => o.status === 'APPROVED');
  const rejectedOrders = orders.filter(o => o.status === 'REJECTED');

  // 필터링된 발주 목록
  const filteredOrders = orderFilter === 'ALL'
    ? orders
    : orders.filter(o => o.status === orderFilter);

  return (
    <div className="admin-dashboard">
      <div className="dashboard-tabs">
        <button
          className={activeTab === 'orders' ? 'active' : ''}
          onClick={() => handleTabChange('orders')}
        >
          📋 발주 관리 {pendingOrders.length > 0 && `(${pendingOrders.length})`}
        </button>
        <button
          className={activeTab === 'logs' ? 'active' : ''}
          onClick={() => handleTabChange('logs')}
        >
          📊 활동 로그
        </button>
      </div>

      {activeTab === 'orders' ? (
        <>
          <div className="dashboard-controls">
            <div className="stats-cards">
              <div
                className={`stat-card total ${orderFilter === 'ALL' ? 'active' : ''}`}
                onClick={() => setOrderFilter('ALL')}
                style={{ cursor: 'pointer' }}
              >
                <div className="stat-number">{orders.length}</div>
                <div className="stat-label">📊 전체</div>
              </div>
              <div
                className={`stat-card pending ${orderFilter === 'PENDING_APPROVAL' ? 'active' : ''}`}
                onClick={() => setOrderFilter('PENDING_APPROVAL')}
                style={{ cursor: 'pointer' }}
              >
                <div className="stat-number">{pendingOrders.length}</div>
                <div className="stat-label">⏳ 승인 대기</div>
              </div>
              <div
                className={`stat-card approved ${orderFilter === 'APPROVED' ? 'active' : ''}`}
                onClick={() => setOrderFilter('APPROVED')}
                style={{ cursor: 'pointer' }}
              >
                <div className="stat-number">{approvedOrders.length}</div>
                <div className="stat-label">✅ 승인됨</div>
              </div>
              <div
                className={`stat-card rejected ${orderFilter === 'REJECTED' ? 'active' : ''}`}
                onClick={() => setOrderFilter('REJECTED')}
                style={{ cursor: 'pointer' }}
              >
                <div className="stat-number">{rejectedOrders.length}</div>
                <div className="stat-label">❌ 거부됨</div>
              </div>
            </div>
            <button onClick={loadOrders} className="refresh-btn" disabled={loading}>
              🔄 새로고침
            </button>
          </div>

          <div className="logs-container">
            {loading ? (
              <div className="loading">로딩 중...</div>
            ) : filteredOrders.length === 0 ? (
              <div className="no-logs">
                {orderFilter === 'ALL' ? '발주 내역이 없습니다' : '해당 상태의 발주가 없습니다'}
              </div>
            ) : (
              <div className="orders-grid">
                {filteredOrders.map((order) => (
                  <div key={order.orderId} className="order-card">
                    <div className="order-header">
                      <span className="order-id">{order.orderId}</span>
                      {getStatusBadge(order.status)}
                    </div>
                    <div className="order-body">
                      <div className="order-row">
                        <span className="label">신청자:</span>
                        <span className="value">{order.createdByName || order.createdBy || '알 수 없음'}</span>
                      </div>
                      <div className="order-row">
                        <span className="label">부품:</span>
                        <span className="value">{order.partId}</span>
                      </div>
                      <div className="order-row">
                        <span className="label">공급사:</span>
                        <span className="value">{order.supplierName}</span>
                      </div>
                      <div className="order-row">
                        <span className="label">수량:</span>
                        <span className="value">{parseInt(order.quantity).toLocaleString()}개</span>
                      </div>
                      <div className="order-row">
                        <span className="label">총액:</span>
                        <span className="value amount">{parseInt(order.totalAmount).toLocaleString()}원</span>
                      </div>
                      <div className="order-row">
                        <span className="label">생성일:</span>
                        <span className="value">{order.createdAt?.substring(0, 10)}</span>
                      </div>
                    </div>
                    {order.status === 'PENDING_APPROVAL' && (
                      <div className="order-actions">
                        <button
                          className="approve-btn"
                          onClick={() => handleApproveOrder(order.orderId)}
                        >
                          ✅ 승인
                        </button>
                        <button
                          className="reject-btn"
                          onClick={() => handleRejectOrder(order.orderId)}
                        >
                          ❌ 거부
                        </button>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </>
      ) : (
        <>
          <div className="dashboard-controls">
        <div className="filter-buttons">
          <button
            className={filter === 'ALL' ? 'active' : ''}
            onClick={() => setFilter('ALL')}
          >
            전체 ({logs.length})
          </button>
          <button
            className={filter === 'LOGIN_SUCCESS' ? 'active' : ''}
            onClick={() => setFilter('LOGIN_SUCCESS')}
          >
            🔐 로그인
          </button>
          <button
            className={filter === 'INVENTORY_CHECK' ? 'active' : ''}
            onClick={() => setFilter('INVENTORY_CHECK')}
          >
            📦 재고 조회
          </button>
          <button
            className={filter === 'QUOTATION_COMPARE' ? 'active' : ''}
            onClick={() => setFilter('QUOTATION_COMPARE')}
          >
            💰 견적 비교
          </button>
          <button
            className={filter === 'ORDER_CREATE' ? 'active' : ''}
            onClick={() => setFilter('ORDER_CREATE')}
          >
            📝 발주 생성
          </button>
        </div>
        <button onClick={loadLogs} className="refresh-btn" disabled={loading}>
          🔄 새로고침
        </button>
      </div>

      <div className="logs-container">
        {loading ? (
          <div className="loading">로딩 중...</div>
        ) : filteredLogs.length === 0 ? (
          <div className="no-logs">활동 로그가 없습니다</div>
        ) : (
          <div className="logs-table">
            {filteredLogs.map((log, index) => (
              <div key={log.logId || index} className="log-row">
                <div className="log-main">
                  <div className="log-header">
                    {getActionBadge(log.action)}
                    <span className="log-user">
                      {log.userName || '알 수 없음'}
                      {log.userDepartment && ` (${log.userDepartment})`}
                    </span>
                    <span className="log-time">{formatTime(log.timestamp)}</span>
                  </div>
                  <div className="log-details">{log.details}</div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
        </>
      )}
    </div>
  );
}

export default AdminDashboard;
