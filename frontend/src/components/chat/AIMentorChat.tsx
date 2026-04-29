'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import { clsx } from 'clsx';
import {
  Sparkles,
  Send,
  X,
  Minimize2,
  Maximize2,
  Globe,
  User,
} from 'lucide-react';
import { api } from '@/lib/api';

// ── Types ──────────────────────────────────────────────────────────

interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  locale?: 'en' | 'ur';
}

interface ChatBubbleProps {
  message: ChatMessage;
}

// ── Chat Bubble ────────────────────────────────────────────────────

/**
 * ChatBubble — a single message bubble.
 *
 * UI/UX: Warm, soft bubbles. Assistant uses gradient violet,
 * user uses sky blue. RTL support for Urdu messages.
 */
function ChatBubble({ message }: ChatBubbleProps) {
  const isUser = message.role === 'user';
  const isRtl = message.locale === 'ur';

  return (
    <div
      className={clsx('flex gap-2', isUser ? 'flex-row-reverse' : 'flex-row')}
      dir={isRtl ? 'rtl' : 'ltr'}
    >
      {/* Avatar */}
      <div
        className={clsx(
          'flex items-center justify-center w-8 h-8 rounded-full shrink-0 mt-1',
          isUser ? 'bg-sky-100 text-sky-600' : 'bg-violet-100 text-violet-600',
        )}
      >
        {isUser ? (
          <User className="w-4 h-4" />
        ) : (
          <Sparkles className="w-4 h-4" />
        )}
      </div>

      {/* Bubble */}
      <div
        className={clsx(
          'max-w-[75%] px-4 py-2.5 rounded-2xl text-sm leading-relaxed',
          isUser
            ? 'bg-gradient-to-br from-sky-500 to-blue-600 text-white rounded-tr-sm'
            : 'bg-white border border-slate-200 text-slate-700 rounded-tl-sm shadow-sm',
          isRtl && 'font-urdu',
        )}
      >
        <p>{message.content}</p>
        <p
          className={clsx(
            'text-[10px] mt-1',
            isUser ? 'text-sky-100' : 'text-slate-400',
          )}
        >
          {new Date(message.timestamp).toLocaleTimeString([], {
            hour: '2-digit',
            minute: '2-digit',
          })}
        </p>
      </div>
    </div>
  );
}

// ── Typing Indicator ───────────────────────────────────────────────

function TypingIndicator() {
  return (
    <div className="flex gap-2 flex-row">
      <div className="flex items-center justify-center w-8 h-8 rounded-full bg-violet-100 text-violet-600 shrink-0 mt-1">
        <Sparkles className="w-4 h-4" />
      </div>
      <div className="bg-white border border-slate-200 rounded-2xl rounded-tl-sm px-4 py-3 shadow-sm">
        <div className="flex gap-1.5">
          <span className="w-2 h-2 bg-violet-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
          <span className="w-2 h-2 bg-violet-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
          <span className="w-2 h-2 bg-violet-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
        </div>
      </div>
    </div>
  );
}

// ── Quick Suggestions ──────────────────────────────────────────────

const SUGGESTIONS_EN = [
  'Show attendance trends',
  'Fee defaulters in Class 10',
  'Generate lesson plan',
];

const SUGGESTIONS_UR = [
  'حاضری کی رپورٹ دکھائیں',
  'کلاس 10 کے فیس ڈیفالٹرز',
  'سبق کی منصوبہ بندی بنائیں',
];

// ── AI Mentor Chat Widget ──────────────────────────────────────────

/**
 * AIMentorChat — floating academic mentor chat widget.
 *
 * UI/UX: NOT ChatGPT-like. Uses warm gradient header with
 * Sparkles icon (education-centric). Soft bubbles. Bilingual
 * EN/UR with RTL support in input and messages.
 *
 * Currently mocked — send/receive simulates AI response.
 * Will be wired to the Supervisor Agent endpoint later.
 */
export function AIMentorChat() {
  const [isOpen, setIsOpen] = useState(false);
  const [isMinimized, setIsMinimized] = useState(false);
  const [locale, setLocale] = useState<'en' | 'ur'>('en');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const messagesRef = useRef<ChatMessage[]>([]);

  // Keep ref in sync
  useEffect(() => {
    messagesRef.current = messages;
  }, [messages]);

  const isRtl = locale === 'ur';

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  // Welcome message on first open
  useEffect(() => {
    if (isOpen && messages.length === 0) {
      const welcome =
        locale === 'ur'
          ? 'السلام علیکم! میں آپ کا اکیڈمک اسسٹنٹ ہوں۔ میں آپ کی حاضری، فیس، یا سبق کی منصوبہ بندی میں مدد کر سکتا ہوں۔'
          : "Hello! I'm your Academic Mentor. I can help you with attendance, fees, lesson planning, and more. How can I assist you today?";

      setMessages([
        {
          id: 'welcome',
          role: 'assistant',
          content: welcome,
          timestamp: new Date().toISOString(),
          locale,
        },
      ]);
    }
  }, [isOpen, locale, messages.length]);

  const handleSend = useCallback(async () => {
    if (!input.trim()) return;

    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: input.trim(),
      timestamp: new Date().toISOString(),
      locale,
    };

    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setIsTyping(true);

    try {
      // Build conversation history from ref (last 20 messages)
      const currentMessages = messagesRef.current;
      const apiMessages = currentMessages
        .slice(-19)
        .map((m) => ({ role: m.role, content: m.content }))
        .concat([{ role: 'user' as const, content: userMsg.content }]);

      const response = await api<{ text: string; usage?: object }>('/v1/chat', {
        method: 'POST',
        body: JSON.stringify({
          messages: apiMessages,
          locale,
        }),
      });

      const aiMsg: ChatMessage = {
        id: `ai-${Date.now()}`,
        role: 'assistant',
        content: response.text,
        timestamp: new Date().toISOString(),
        locale,
      };

      setMessages((prev) => [...prev, aiMsg]);
    } catch {
      // Fallback response on API error
      const errorMsg =
        locale === 'ur'
          ? 'معذرت، AI سروس سے رابطہ نہیں ہو سکا۔ براہ کرم دوبارہ کوشش کریں۔'
          : "I'm sorry, I couldn't reach the AI service. Please try again in a moment.";

      const aiMsg: ChatMessage = {
        id: `ai-error-${Date.now()}`,
        role: 'assistant',
        content: errorMsg,
        timestamp: new Date().toISOString(),
        locale,
      };

      setMessages((prev) => [...prev, aiMsg]);
    } finally {
      setIsTyping(false);
    }
  }, [input, locale]);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const toggleLocale = () => {
    setLocale((prev) => (prev === 'en' ? 'ur' : 'en'));
  };

  // ── Floating Toggle Button ────────────────────────────────────

  if (!isOpen) {
    return (
      <button
        onClick={() => setIsOpen(true)}
        className="fixed bottom-6 right-6 z-50 flex items-center justify-center w-14 h-14 rounded-2xl bg-gradient-to-br from-violet-500 to-purple-600 text-white shadow-lg hover:shadow-xl transition-all hover:scale-105 active:scale-95"
        aria-label="Open AI Mentor Chat"
      >
        <Sparkles className="w-6 h-6" />
      </button>
    );
  }

  // ── Chat Window ───────────────────────────────────────────────

  const suggestions = locale === 'en' ? SUGGESTIONS_EN : SUGGESTIONS_UR;

  return (
    <div
      className={clsx(
        'fixed z-50 bg-white rounded-2xl shadow-2xl border border-slate-200 overflow-hidden transition-all duration-300',
        isMinimized
          ? 'bottom-6 right-6 w-80 h-14'
          : 'bottom-6 right-6 w-[calc(100vw-2rem)] sm:w-96 h-[min(36rem,calc(100vh-6rem))]',
      )}
      dir={isRtl ? 'rtl' : 'ltr'}
    >
      {/* Header */}
      <div className="bg-gradient-to-r from-violet-500 to-purple-600 px-4 py-3 flex items-center gap-3">
        <div className="flex items-center justify-center w-9 h-9 rounded-xl bg-white/20">
          <Sparkles className="w-5 h-5 text-white" />
        </div>
        <div className="flex-1">
          <p className="font-semibold text-white text-sm">AI Academic Mentor</p>
          <p className="text-xs text-violet-200">Ask me anything about your school</p>
        </div>

        <div className="flex items-center gap-1">
          <button
            onClick={toggleLocale}
            className="p-1.5 rounded-lg hover:bg-white/20 text-white transition-colors"
            aria-label="Switch language"
          >
            <Globe className="w-4 h-4" />
          </button>
          <button
            onClick={() => setIsMinimized(!isMinimized)}
            className="p-1.5 rounded-lg hover:bg-white/20 text-white transition-colors"
            aria-label={isMinimized ? 'Maximize' : 'Minimize'}
          >
            {isMinimized ? (
              <Maximize2 className="w-4 h-4" />
            ) : (
              <Minimize2 className="w-4 h-4" />
            )}
          </button>
          <button
            onClick={() => setIsOpen(false)}
            className="p-1.5 rounded-lg hover:bg-white/20 text-white transition-colors"
            aria-label="Close chat"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Messages */}
      {!isMinimized && (
        <>
          <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-slate-50" style={{ maxHeight: 'calc(100% - 8rem - 3.5rem)' }}>
            {messages.map((msg) => (
              <ChatBubble key={msg.id} message={msg} />
            ))}
            {isTyping && <TypingIndicator />}

            {/* Quick Suggestions (only show on empty chat) */}
            {messages.length <= 1 && !isTyping && (
              <div className="flex flex-wrap gap-2 pt-2">
                {suggestions.map((s, i) => (
                  <button
                    key={i}
                    onClick={() => setInput(s)}
                    className="px-3 py-1.5 rounded-full bg-white border border-violet-200 text-violet-600 text-xs font-medium hover:bg-violet-50 transition-colors"
                  >
                    {s}
                  </button>
                ))}
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Input */}
          <div className="px-3 py-3 bg-white border-t border-slate-100">
            <div className="flex items-end gap-2">
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder={
                  locale === 'ur'
                    ? 'اپنا سوال لکھیں...'
                    : 'Type your question...'
                }
                rows={1}
                dir={isRtl ? 'rtl' : 'ltr'}
                className={clsx(
                  'flex-1 resize-none rounded-xl border border-slate-200 px-3 py-2.5 text-sm text-slate-900 bg-white',
                  'focus:outline-none focus:ring-2 focus:ring-violet-400 focus:border-transparent',
                  'max-h-24 placeholder:text-slate-400',
                  isRtl && 'font-urdu',
                )}
              />
              <button
                onClick={handleSend}
                disabled={!input.trim() || isTyping}
                className={clsx(
                  'flex items-center justify-center w-10 h-10 rounded-xl transition-all shrink-0',
                  'min-w-[40px] min-h-[40px]',
                  input.trim() && !isTyping
                    ? 'bg-gradient-to-r from-violet-500 to-purple-600 text-white shadow-md hover:shadow-lg active:scale-95'
                    : 'bg-slate-100 text-slate-300 cursor-not-allowed',
                )}
                aria-label="Send message"
              >
                <Send className="w-4 h-4" />
              </button>
            </div>
            <p className="text-[10px] text-slate-400 mt-1.5 text-center">
              {locale === 'ur'
                ? 'اے آئی غلطیاں کر سکتا ہے۔ اہم معلومات کی تصدیق کریں۔'
                : 'AI can make mistakes. Verify important information.'}
            </p>
          </div>
        </>
      )}
    </div>
  );
}
