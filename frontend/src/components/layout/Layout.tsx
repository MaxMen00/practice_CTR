import { NavLink, Outlet } from "react-router-dom";

const navItems = [
  { to: "/", label: "Панель" },
  { to: "/upload", label: "Загрузка данных" },
  { to: "/departments", label: "Отделы" },
  { to: "/employees", label: "Сотрудники" },
  { to: "/cases", label: "Кейсы" },
  { to: "/operations", label: "Операции" },
  { to: "/costs/operations", label: "Стоимость операций" },
  { to: "/costs/cases", label: "Стоимость кейсов" },
  { to: "/costs/employees", label: "Стоимость сотрудников" },
  { to: "/costs/departments", label: "Стоимость отделов" },
  { to: "/anomalies", label: "Аномалии" },
  { to: "/reports", label: "Отчёты" },
];

export function Layout() {
  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="brand">
          <strong>Cost Analytics</strong>
          <span>Анализ стоимости операций</span>
        </div>
        <nav className="nav">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              className={({ isActive }) =>
                isActive ? "nav-link active" : "nav-link"
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </aside>
      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
