"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { ArrowUpRight, Layers3 } from "lucide-react";

export function Navigation() {
  const path = usePathname();
  return <header className="top"><div className="nav-wrap"><Link className="brand" href="/" aria-label="FinMate home"><Layers3 size={26} strokeWidth={2.4}/>FinMate</Link><nav aria-label="Main navigation">{[["/","Overview"],["/chat","Assistant"],["/apply","Application"],["/dashboard","Analytics"]].map(([url,title])=><Link key={url} href={url} aria-current={path === url ? "page" : undefined}>{title}</Link>)}</nav><Link className="nav-cta" href="/apply">Start application <ArrowUpRight size={15}/></Link></div></header>;
}
