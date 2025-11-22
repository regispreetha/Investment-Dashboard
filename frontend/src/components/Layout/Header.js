import React from 'react';
import { FiMenu, FiMoon, FiSun, FiLogOut } from 'react-icons/fi';
import './Layout.css';

function Header({ theme, toggleTheme, onLogout, toggleSidebar }) {
  return (
    <header className="header">
      <div className="header-left">
        <button className="icon-button" onClick={toggleSidebar}>
          <FiMenu size={24} />
        </button>
        <h1 className="header-title">Investment Portfolio Dashboard</h1>
      </div>

      <div className="header-right">
        <button className="icon-button" onClick={toggleTheme} title="Toggle theme">
          {theme === 'light' ? <FiMoon size={20} /> : <FiSun size={20} />}
        </button>

        <button className="icon-button" onClick={onLogout} title="Logout">
          <FiLogOut size={20} />
        </button>
      </div>
    </header>
  );
}

export default Header;
