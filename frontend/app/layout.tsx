import type { Metadata } from "next";
import "../styles/globals.css";

export const metadata: Metadata = {
  title: "FinSight AI",
  description: "AI-powered investment research terminal",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-background text-white antialiased">
        {children}
      </body>
    </html>
  );
}
