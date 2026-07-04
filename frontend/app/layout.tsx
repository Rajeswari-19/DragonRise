import "../styles/globals.css";

export const metadata = {
  title: "DragonRise",
  description: "Your habits, given scales and wings.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="bg-void text-white min-h-screen">{children}</body>
    </html>
  );
}
