/*
 * src/components/dashboard/NotificationBell.jsx
 * =============================================
 * MVC ROLE: VIEW + inline CONTROLLER. The top-bar bell: fetches the unread
 * notification count and navigates to /notifications on click. Self-contained so
 * the shared DashboardLayout can drop it into both the desktop and mobile bars.
 */

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { IconBell } from "./DashboardIcons";
import { unreadCount } from "../../services/notificationApi";

export default function NotificationBell() {
  const navigate = useNavigate();
  const [count, setCount] = useState(0);

  useEffect(() => {
    let active = true;
    unreadCount()
      .then((n) => active && setCount(n))
      .catch(() => {});
    return () => {
      active = false;
    };
  }, []);

  return (
    <button
      onClick={() => navigate("/notifications")}
      className="relative grid h-10 w-10 place-items-center rounded-full text-muted transition hover:bg-surface"
      title="Notifications"
      aria-label="Notifications"
    >
      <IconBell className="h-5 w-5" />
      {count > 0 ? (
        <span className="absolute -right-0.5 -top-0.5 grid h-4 min-w-[16px] place-items-center rounded-full bg-brand px-1 text-[10px] font-bold text-white">
          {count > 9 ? "9+" : count}
        </span>
      ) : (
        <span className="absolute right-2.5 top-2.5 h-2.5 w-2.5 rounded-full border-2 border-white bg-accent" />
      )}
    </button>
  );
}
