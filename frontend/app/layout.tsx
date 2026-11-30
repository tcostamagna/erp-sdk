import type { Metadata } from "next";
import type { ReactNode } from "react";

import Shell from "@/components/Shell";

import "./globals.css";

export const metadata: Metadata = { title: "SDK Ingeniería · ERP" };

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="es">
      <body>
        <Shell>{children}</Shell>
      </body>
    </html>
  );
}
