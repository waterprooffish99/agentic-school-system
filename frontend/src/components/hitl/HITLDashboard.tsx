'use client';

import { useCallback, useEffect, useState } from 'react';
import { clsx } from 'clsx';
import {
  CheckCircle2,
  XCircle,
  Clock,
  FileText,
  DollarSign,
  AlertTriangle,
  User,
  RefreshCw,
} from 'lucide-react';
import { api } from '@/lib/api';

// ── Types ──────────────────────────────────────────────────────────

interface PendingTransaction {
  id: string;
  tenant_id: string;
  user_id: string;
  amount: number;
  type: string;
  status: string;
  approval_status: string;
  approved_by: string | null;
  reason: string | null;
  created_at: string;
  updated_at: string;
}

interface ApprovalCardProps {
  txn: PendingTransaction;
  onApprove: (id: string) => Promise<void>;
  onReject: (id: string) => Promise<void>;
}

// ── Type Icons Mapping ─────────────────────────────────────────────

const TYPE_ICONS: Record<string, typeof DollarSign> = {
  FeeCollection: DollarSign,
  SalaryPayment: User,
  Expense: AlertTriangle,
};

const TYPE_LABELS: Record<string, string> = {
  FeeCollection: 'Fee Collection',
  SalaryPayment: 'Salary Payment',
  Expense: 'Expense',
};

// ── Approval Card ──────────────────────────────────────────────────

/**
 * ApprovalCard — a single pending action card.
 *
 * UI/UX: Card layout with clear context, proposed-by info,
 * and large friendly Approve/Reject buttons.
 */
function ApprovalCard({ txn, onApprove, onReject }: ApprovalCardProps) {
  const [actioning, setActioning] = useState<string | null>(null);
  const TypeIcon = TYPE_ICONS[txn.type] || FileText;

  const handleAction = async (action: 'approve' | 'reject') => {
    setActioning(action);
    try {
      if (action === 'approve') {
        await onApprove(txn.id);
      } else {
        await onReject(txn.id);
      }
    } finally {
      setActioning(null);
    }
  };

  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden transition-all hover:shadow-md">
      {/* Card Header */}
      <div className="px-5 py-4 bg-gradient-to-r from-amber-50 to-orange-50 border-b border-amber-100">
        <div className="flex items-center gap-3">
          <div className="flex items-center justify-center w-10 h-10 rounded-xl bg-gradient-to-br from-amber-400 to-orange-500">
            <TypeIcon className="w-5 h-5 text-white" />
          </div>
          <div className="flex-1">
            <p className="font-semibold text-slate-800">
              {TYPE_LABELS[txn.type] || txn.type}
            </p>
            <p className="text-xs text-slate-500">
              {new Date(txn.created_at).toLocaleDateString('en-US', {
                year: 'numeric',
                month: 'short',
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit',
              })}
            </p>
          </div>
          <div className="text-right">
            <p className="text-lg font-bold text-slate-800">
              PKR {txn.amount.toLocaleString()}
            </p>
          </div>
        </div>
      </div>

      {/* Card Body */}
      <div className="px-5 py-4">
        {txn.reason && (
          <div className="mb-3 p-3 bg-slate-50 rounded-lg">
            <p className="text-sm text-slate-600">
              <span className="font-medium text-slate-700">Reason: </span>
              {txn.reason}
            </p>
          </div>
        )}

        <div className="flex items-center gap-2 text-xs text-slate-500">
          <Clock className="w-3.5 h-3.5" />
          <span>Queued for approval</span>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="px-5 pb-4 flex gap-3">
        <button
          onClick={() => handleAction('approve')}
          disabled={actioning !== null}
          className={clsx(
            'flex-1 flex items-center justify-center gap-2 py-3 rounded-xl font-semibold text-sm transition-all',
            'min-h-[48px] active:scale-[0.98]',
            actioning === null
              ? 'bg-gradient-to-r from-emerald-500 to-green-600 text-white shadow-md hover:shadow-lg'
              : 'bg-slate-100 text-slate-400 cursor-not-allowed',
          )}
        >
          {actioning === 'approve' ? (
            <Clock className="w-4 h-4 animate-spin" />
          ) : (
            <CheckCircle2 className="w-4 h-4" />
          )}
          {actioning === 'approve' ? 'Processing...' : 'Approve'}
        </button>
        <button
          onClick={() => handleAction('reject')}
          disabled={actioning !== null}
          className={clsx(
            'flex-1 flex items-center justify-center gap-2 py-3 rounded-xl font-semibold text-sm transition-all',
            'min-h-[48px] active:scale-[0.98]',
            actioning === null
              ? 'bg-white border-2 border-rose-300 text-rose-600 hover:bg-rose-50'
              : 'bg-slate-100 text-slate-400 cursor-not-allowed',
          )}
        >
          {actioning === 'reject' ? (
            <Clock className="w-4 h-4 animate-spin" />
          ) : (
            <XCircle className="w-4 h-4" />
          )}
          {actioning === 'reject' ? 'Processing...' : 'Reject'}
        </button>
      </div>
    </div>
  );
}

// ── HITL Widget (embeddable) ────────────────────────────────────────

/**
 * HITLWidget — embeddable pending approvals widget.
 *
 * Stripped of full-page shell so it can live inside the dashboard grid.
 * Fetches transactions filtered by PendingApproval status.
 */
export function HITLWidget() {
  const [pending, setPending] = useState<PendingTransaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchPending = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api<PendingTransaction[]>(
        '/v1/finance/transactions?approval_status=PendingApproval',
      );
      setPending(data);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to load pending approvals';
      setError(message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchPending();
  }, [fetchPending]);

  const handleApprove = useCallback(
    async (id: string) => {
      await api(`/v1/finance/transactions/${id}/approve`, { method: 'PATCH' });
      setPending((prev) => prev.filter((t) => t.id !== id));
    },
    [],
  );

  const handleReject = useCallback(
    async (id: string) => {
      await api(`/v1/finance/transactions/${id}/reject`, { method: 'PATCH' });
      setPending((prev) => prev.filter((t) => t.id !== id));
    },
    [],
  );

  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
      {/* Widget Header */}
      <div className="px-5 py-4 bg-gradient-to-r from-violet-50 to-purple-50 border-b border-violet-100 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="flex items-center justify-center w-9 h-9 rounded-xl bg-gradient-to-br from-violet-500 to-purple-600 shadow-sm">
            <CheckCircle2 className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="font-semibold text-slate-800">Pending Approvals</h3>
            <p className="text-xs text-slate-500">
              {pending.length} item{pending.length !== 1 ? 's' : ''} awaiting review
            </p>
          </div>
        </div>
        <button
          onClick={fetchPending}
          className="p-2 rounded-lg hover:bg-white/60 text-slate-400 hover:text-violet-600 transition-colors"
          aria-label="Refresh"
        >
          <RefreshCw className={clsx('w-4 h-4', loading && 'animate-spin')} />
        </button>
      </div>

      {/* Widget Content */}
      <div className="p-5 space-y-4 max-h-[42rem] overflow-y-auto">
        {loading ? (
          <div className="space-y-4">
            {Array.from({ length: 2 }).map((_, i) => (
              <div key={i} className="h-44 bg-slate-100 rounded-2xl animate-pulse" />
            ))}
          </div>
        ) : error ? (
          <div className="text-center py-10">
            <AlertTriangle className="w-10 h-10 text-rose-400 mx-auto mb-3" />
            <p className="text-rose-600 font-medium text-sm">{error}</p>
            <button
              onClick={fetchPending}
              className="mt-3 px-5 py-2 bg-sky-500 text-white rounded-xl font-medium text-sm hover:bg-sky-600 transition-colors"
            >
              Retry
            </button>
          </div>
        ) : pending.length === 0 ? (
          <div className="text-center py-10">
            <div className="flex items-center justify-center w-14 h-14 rounded-2xl bg-emerald-100 mx-auto mb-3">
              <CheckCircle2 className="w-7 h-7 text-emerald-500" />
            </div>
            <p className="font-semibold text-slate-700">All caught up!</p>
            <p className="text-sm text-slate-500 mt-1">
              No pending approvals at this time
            </p>
          </div>
        ) : (
          pending.map((txn) => (
            <ApprovalCard
              key={txn.id}
              txn={txn}
              onApprove={handleApprove}
              onReject={handleReject}
            />
          ))
        )}
      </div>
    </div>
  );
}

// ── HITL Full Page (legacy, kept for backward compat) ───────────────

/**
 * HITLDashboard — full-page pending approvals screen (legacy).
 * @deprecated Use HITLWidget inside the dashboard grid instead.
 */
export function HITLDashboard() {
  return <HITLWidget />;
}
