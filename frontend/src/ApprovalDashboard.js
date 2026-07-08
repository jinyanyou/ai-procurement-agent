import React, { useState, useEffect } from 'react';
import './AdminDashboard.css';

const API_URL = process.env.REACT_APP_API_URL?.replace('/chat', '') || 'http://localhost:3001';

function ApprovalDashboard({ user, onClose }) {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [orderFilter, setOrderFilter] = useState('ALL');

  useEffect(() => {
    loadOrders();
  }, []);

  const loadOrders = async () => {
    setLoading(true);
    try {
      const token = sessionStorage.getItem('idToken');
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': token ? `Bearer ${token}` : '',
        },
        body: JSON.stringify({
          message: '발주 내역',
          sessionId: `dashboard-${Date.now()}`,
          userId: user.userId,
          userName: user.name,
          userRole: user.role,
          approvalPermission: user.approvalPermission || user.role === 'admin'
        }),
      });

      const data = await response.json();
      if (data.reply) {
        try {
          const tableData = JSON.parse(data.reply);
          if (tableData.type === 'order_list_table' && tableData.items) {
            setOrders(tableData.items);
          }
        } catch (e) {
          console.error('Failed to parse order data:', e);
        }
      }
    } catch (err) {
      console.error('Failed to load orders:', err);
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
          sessionId: `approval-${Date.now()}`,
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
    if (reason === null) return;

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
          sessionId: `approval-${Date.now()}`,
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

  const filteredOrders = orderFilter === 'ALL'
    ? orders
    : orders.filter(o => o.status === orderFilter);

  // 권한에 따라 필터링
  const visibleOrders = filteredOrders.filter(order => {
    if (user.role === 'admin' || user.role === 'president') {
      return true; // 관리자와 사장은 모든 발주 확인
    } else if (user.role === 'team_leader') {
      // 팀장은 자기 팀 발주만 (추후 확장 가능)
      return true;
    }
    return false;
  });

  return (
    <div className="admin-dashboard">
      <div className="dashboard-header">
        <h2>📋 발주 관리 대시보드</h2>
        <button onClick={onClose} className="close-btn">✕ 닫기</button>
      </div>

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
        ) : visibleOrders.length === 0 ? (
          <div className="no-logs">
            {orderFilter === 'ALL' ? '발주 내역이 없습니다' : '해당 상태의 발주가 없습니다'}
          </div>
        ) : (
          <div className="orders-grid">
            {visibleOrders.map((order) => (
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
    </div>
  );
}

export default ApprovalDashboard;
