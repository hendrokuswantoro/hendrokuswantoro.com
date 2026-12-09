import type { Metadata, Viewport } from "next";
import { Plus_Jakarta_Sans } from "next/font/google";
import { SITE } from "@/content/nav";
import "./globals.css";

const SKRIP_TEMA =
  'try{var t=localStorage.getItem("hk-tema");' +
  'if(t==="dark")document.documentElement.setAttribute("data-theme","dark")}catch(e){}';

const jakarta = Plus_Jakarta_Sans({
  subsets: ["latin", "latin-ext"],
  weight: ["400", "500", "600", "700"],
  display: "swap",
  variable: "--font-jakarta",
});

export const metadata: Metadata = {
  metadataBase: new URL(SITE.url),
  title: {
    default: "Hendro Kuswantoro",
    template: "%s",
  },
  description: "I make maps and map apps in Yogyakarta.",
  authors: [{ name: SITE.name, url: SITE.url }],
  manifest: "/site.webmanifest",
  icons: {
    icon: [{ url: "/assets/img/favicon.svg", type: "image/svg+xml" }],
    apple: [{ url: "/assets/img/apple-touch-icon.png" }],
  },
  openGraph: {
    type: "website",
    siteName: SITE.name,
    locale: "en_US",
    alternateLocale: "id_ID",
    images: ["/assets/img/og-cover.png?v=9d765120bd"],
  },
  twitter: { card: "summary_large_image", images: ["/assets/img/og-cover.png?v=9d765120bd"] },
};

export const viewport: Viewport = {
  themeColor: "#f6f6f6",
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={jakarta.variable}>
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html: SKRIP_TEMA,
          }}
        />
      </head>
      <body>{children}</body>
    </html>
  );
}
