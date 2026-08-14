import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { Sidebar } from "@/components/layout/Sidebar";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Manufacturing Intelligence AI",
  description: "Enterprise Manufacturing Intelligence AI Dashboard",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.className} flex h-screen overflow-hidden bg-slate-950 text-slate-50`}>
        <Sidebar />
        <main className="flex-1 overflow-y-auto bg-slate-950/50 p-8">
          {children}
        </main>
      </body>
    </html>
  );
}
