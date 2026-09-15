import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "EduPredict | Student Performance Intelligence & Early Intervention Platform",
  description: "Assistive academic analytics platform for early student risk identification, explainable predictions, and evidence-based intervention tracking.",
  icons: {
    icon: "/favicon.ico",
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-50 font-sans text-slate-900">
        {children}
      </body>
    </html>
  );
}
