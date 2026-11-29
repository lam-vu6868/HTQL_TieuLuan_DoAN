// src/App.jsx
import { useState } from 'react'

function App() {
  const [count, setCount] = useState(0)

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800">
      {/* Header */}
      <header className="border-b border-slate-200 bg-white/80 backdrop-blur sticky top-0 z-10">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-2">
            <div className="grid h-8 w-8 place-items-center rounded-lg bg-cyan-500 text-white font-bold">
              ⚛
            </div>
            <span className="font-semibold tracking-tight">My React App</span>
          </div>
          <nav className="hidden gap-6 text-sm text-slate-600 sm:flex">
            <a href="#home" className="hover:text-cyan-600 transition">Home</a>
            <a href="#features" className="hover:text-cyan-600 transition">Features</a>
            <a href="#about" className="hover:text-cyan-600 transition">About</a>
          </nav>
        </div>
      </header>

      {/* Hero */}
      <main id="home" className="mx-auto max-w-5xl px-6 py-16 sm:py-24">
        <div className="text-center">
          <span className="inline-block rounded-full bg-cyan-100 px-3 py-1 text-xs font-medium text-cyan-700">
            ✨ Bắt đầu với Vite + React + Tailwind
          </span>
          <h1 className="mt-6 text-4xl font-bold tracking-tight text-slate-900 sm:text-5xl">
            Xin chào, <span className="text-cyan-600">React!</span>
          </h1>
          <p className="mx-auto mt-4 max-w-xl text-base text-slate-600">
            Đây là trang khởi đầu của bạn. Chỉnh sửa{' '}
            <code className="rounded bg-slate-200 px-1.5 py-0.5 text-sm">src/App.jsx</code>{' '}
            và lưu lại để thấy thay đổi ngay lập tức.
          </p>

          <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
            <button
              onClick={() => setCount((c) => c + 1)}
              className="rounded-lg bg-cyan-600 px-5 py-2.5 text-sm font-medium text-white shadow-sm transition hover:bg-cyan-700 active:scale-95"
            >
              Đã bấm {count} lần
            </button>
            <a
              href="https://react.dev"
              target="_blank"
              rel="noreferrer"
              className="rounded-lg border border-slate-300 bg-white px-5 py-2.5 text-sm font-medium text-slate-700 transition hover:bg-slate-100"
            >
              Tài liệu React →
            </a>
          </div>
        </div>

        {/* Feature cards */}
        <section id="features" className="mt-20 grid gap-6 sm:grid-cols-3">
          {[
            {
              icon: '⚡',
              title: 'Vite siêu nhanh',
              desc: 'Hot Module Replacement tức thì, build cực nhẹ.',
            },
            {
              icon: '🎨',
              title: 'Tailwind CSS',
              desc: 'Utility-first, không cần rời khỏi file JSX.',
            },
            {
              icon: '🧩',
              title: 'Dễ mở rộng',
              desc: 'Thêm router, state management, API... tùy ý.',
            },
          ].map((f) => (
            <div
              key={f.title}
              className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm transition hover:shadow-md hover:-translate-y-0.5"
            >
              <div className="text-2xl">{f.icon}</div>
              <h3 className="mt-3 font-semibold text-slate-900">{f.title}</h3>
              <p className="mt-1 text-sm text-slate-600">{f.desc}</p>
            </div>
          ))}
        </section>

        {/* About */}
        <section
          id="about"
          className="mt-16 rounded-2xl bg-gradient-to-br from-cyan-500 to-blue-600 p-8 text-white sm:p-12"
        >
          <h2 className="text-2xl font-bold">Sẵn sàng để xây dựng 🚀</h2>
          <p className="mt-2 max-w-2xl text-sm text-cyan-50">
            Đây chỉ là điểm khởi đầu. Hãy thay đổi component này, thêm
            route, kết nối API backend FastAPI của bạn và bắt đầu xây dựng
            sản phẩm thật.
          </p>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-white py-6 text-center text-sm text-slate-500">
        Built with ⚛ React · ⚡ Vite · 🎨 Tailwind v3.4
      </footer>
    </div>
  )
}

export default App