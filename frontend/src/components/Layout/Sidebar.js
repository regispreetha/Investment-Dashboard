import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { FiHome, FiCreditCard, FiTrendingUp, FiPieChart } from 'react-icons/fi';
import './Layout.css';

function Sidebar({ isOpen }) {
  const location = useLocation();

  const menuItems = [
    { path: '/dashboard', icon: FiHome, label: 'Dashboard' },
    { path: '/accounts', icon: FiCreditCard, label: 'Accounts' },
    { path: '/analytics', icon: FiTrendingUp, label: 'Analytics' },
  ];

  return (
    <aside className={`sidebar ${isOpen ? 'open' : 'closed'}`}>
      <nav className="sidebar-nav">
        {menuItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.path;

          return (
            <Link
              key={item.path}
              to={item.path}
              className={`sidebar-item ${isActive ? 'active' : ''}`}
            >
              <Icon size={20} />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}

export default Sidebar;
