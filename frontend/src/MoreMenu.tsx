import React, { useEffect, useRef, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { ChevronDown, Menu, type LucideIcon } from 'lucide-react';

export interface NavItem {
    to: string;
    label: string;
    icon: LucideIcon;
}

/** Dropdown in the navbar with the pages that are not needed at hand all the time. */
const MoreMenu: React.FC<{ items: NavItem[] }> = ({ items }) => {
    const [open, setOpen] = useState(false);
    const root = useRef<HTMLDivElement>(null);
    const trigger = useRef<HTMLButtonElement>(null);
    const { pathname } = useLocation();
    const current = items.some(item => item.to === pathname);

    useEffect(() => setOpen(false), [pathname]);

    useEffect(() => {
        if (!open) return;
        // Capture phase: the topology canvas stops mouse events before they bubble up here
        const onPointerDown = (e: PointerEvent) => {
            if (!root.current?.contains(e.target as Node)) setOpen(false);
        };
        const onKeyDown = (e: KeyboardEvent) => {
            if (e.key !== 'Escape') return;
            setOpen(false);
            trigger.current?.focus();
        };
        document.addEventListener('pointerdown', onPointerDown, true);
        document.addEventListener('keydown', onKeyDown);
        return () => {
            document.removeEventListener('pointerdown', onPointerDown, true);
            document.removeEventListener('keydown', onKeyDown);
        };
    }, [open]);

    return (
        <div
            ref={root}
            className="relative"
            onBlur={e => {
                if (e.relatedTarget && !e.currentTarget.contains(e.relatedTarget)) setOpen(false);
            }}
        >
            <button
                ref={trigger}
                type="button"
                aria-expanded={open}
                aria-controls="more-menu"
                onClick={() => setOpen(o => !o)}
                className={`flex items-center gap-1.5 px-1 min-[360px]:px-2 sm:px-3 py-2.5 sm:py-1.5 rounded-lg text-[11px] sm:text-xs font-black uppercase tracking-wide whitespace-nowrap transition-all ${
                    current
                        ? 'bg-slate-50 text-blue-600'
                        : open
                            ? 'bg-slate-50 text-slate-600'
                            : 'text-slate-400 hover:text-slate-600 hover:bg-slate-50/50'
                }`}
            >
                <Menu size={14} className="hidden sm:block" />
                Więcej
                <ChevronDown size={13} className={`transition-transform duration-200 ${open ? 'rotate-180' : ''}`} />
            </button>

            {open && (
                <div
                    id="more-menu"
                    className="absolute top-full right-0 sm:right-auto sm:left-0 mt-2 w-56 p-2 bg-white rounded-2xl border border-slate-100 shadow-[0_8px_30px_rgba(0,0,0,0.12)]"
                >
                    {items.map(({ to, label, icon: Icon }) => (
                        <Link
                            key={to}
                            to={to}
                            aria-current={to === pathname ? 'page' : undefined}
                            onClick={() => setOpen(false)}
                            className={`flex items-center gap-3 px-3 py-3 sm:py-2.5 rounded-xl text-xs font-black uppercase tracking-wide transition-all ${
                                to === pathname
                                    ? 'bg-slate-50 text-blue-600'
                                    : 'text-slate-500 hover:text-slate-900 hover:bg-slate-50'
                            }`}
                        >
                            <Icon size={15} />
                            {label}
                        </Link>
                    ))}
                </div>
            )}
        </div>
    );
};

export default MoreMenu;
