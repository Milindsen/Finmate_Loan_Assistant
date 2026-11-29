import type { Metadata } from "next";
import { GeistSans } from "geist/font/sans";
import { GeistMono } from "geist/font/mono";
import { Navigation } from "./components/navigation";
import "./globals.css";

export const metadata: Metadata = { title: "FinMate — Loan workspace", description: "Explore fictional loan applications, repayment plans and lending operations." };
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return <html lang="en" className={GeistSans.variable + " " + GeistMono.variable}><body><a className="skip" href="#main">Skip to content</a><Navigation/><main id="main">{children}</main><footer className="foot"><span>FinMate</span><span>Fictional lending workspace · All amounts in INR</span></footer></body></html>;
}
