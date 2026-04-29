'use client';

import { useCallback, useEffect, useState } from 'react';
import { clsx } from 'clsx';
import {
  DollarSign,
  RefreshCw,
  CheckCircle2,
  XCircle,
  Clock,
  FileText,
  AlertTriangle,
  User,
} from 'lucide-react';
import { DashboardLayout } from '@/components/dashboard/DashboardLayout';
import {
  fetchTransactions as apiFetchTransactions,
  approveTransaction,
  rejectTransaction,
  Transaction,
} from '@/lib/api';
import toast, { Toaster } from 'react-hot-toast';


// ── Type Icons Mapping ─────────────────────────────────────────────

const TYPE_ICONS: Record<string, typeof DollarSign> = {
  FeeCollection: DollarSign,
  SalaryPayment: User,
  Expense: AlertTriangle,
};

const STATUS_BADGES: Record<string, { bg: string; text: string; label: string; icon: typeof CheckCircle2 }> = {
  PendingApproval: { bg: 'bg-amber-100', text: 'text-amber-700', label: 'Pending', icon: Clock },
  Approved: { bg: 'bg-emerald-100', text: 'text-emerald-700', label: 'Approved', icon: CheckCircle2 },
  Rejected: { bg: 'bg-rose-100', text: 'text-rose-700', label: 'Rejected', icon: XCircle },
  Completed: { bg: 'bg-sky-100', text: 'text-sky-700', label: 'Completed', icon: CheckCircle2 },
};

// ── Page ─────────────────────────────────────────────────────────────────

export default function FinancePage() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [actioningId, setActioningId] = useState<string | null>(null);

  const loadTransactions = useCallback(async () => {
    setLoading(true);
    try {
      const data = await apiFetchTransactions({
        approvalStatus: statusFilter === '' ? undefined : (statusFilter as 'PendingApproval' | 'Approved' | 'Rejected'),
        limit: 200,
      });
      setTransactions(Array.isArray(data) ? data : []);
    } catch (err) { // Changed to err
      console.error("Fetch failed:", err); // Explicitly use err
      toast.error('Failed to load transactions.');
      setTransactions([]);
    } finally {
      setLoading(false);
    }
  }, [statusFilter]);

  useEffect(() => {
    loadTransactions();
  }, [loadTransactions]);

  const handleApprove = useCallback(
    async (id: string) => {
      setActioningId(id);
      try {
        await approveTransaction(id);
        toast.success('Transaction approved successfully!');
        loadTransactions(); // Refresh data
      } catch (err) { // Changed to err
        console.error("Fetch failed:", err); // Explicitly use err
        toast.error('Failed to approve transaction.');
      } finally {
        setActioningId(null);
      }
    },
    [loadTransactions],
  );

  const handleReject = useCallback(
    async (id: string) => {
      setActioningId(id);
      try {
        await rejectTransaction(id);
        toast.success('Transaction rejected successfully!');
        loadTransactions(); // Refresh data
      } catch (err) { // Changed to err
        console.error("Fetch failed:", err); // Explicitly use err
        toast.error('Failed to reject transaction.');
      } finally {
        setActioningId(null);
      }
    },
    [loadTransactions],
  );

  const totalAmount = transactions.reduce((s, t) => s + t.amount, 0);
  const pendingAmount = transactions
    .filter((t) => t.approval_status === 'PendingApproval')
    .reduce((s, t) => s + t.amount, 0);

  return (
    <DashboardLayout>
      <Toaster /> {/* Toast notifications container */}
      <div className="space-y-6 animate-fade-in">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="flex items-center justify-center w-11 h-11 rounded-xl bg-gradient-to-br from-amber-500 to-orange-600 shadow-sm">
              <DollarSign className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-slate-800">Finance</h1>
              <p className="text-sm text-slate-500">Transaction ledger and approvals</p>
            </div>
          </div>
          <button
            onClick={loadTransactions}
            className="flex items-center gap-2 px-4 py-2 rounded-xl border border-slate-200 text-sm text-slate-600 hover:bg-slate-50 transition-colors"
          >
            <RefreshCw className={clsx('w-4 h-4', loading && 'animate-spin')} />
            Refresh
          </button>
        </div>

        {/* Summary Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm px-5 py-5">
            <p className="text-sm text-slate-500 font-medium">Total Transactions</p>
            <p className="mt-2 text-2xl font-extrabold text-slate-800">{transactions.length}</p>
          </div>
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm px-5 py-5">
            <p className="text-sm text-slate-500 font-medium">Total Volume</p>
            <p className="mt-2 text-2xl font-extrabold bg-clip-text text-transparent from-violet-600 to-purple-600">
              PKR {totalAmount.toLocaleString()}
            </p>
          </div>
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm px-5 py-5">
            <p className="text-sm text-slate-500 font-medium">Pending Approval</p>
            <p className="mt-2 text-2xl font-extrabold bg-clip-text text-transparent from-amber-500 to-orange-600">
              PKR {pendingAmount.toLocaleString()}
            </p>
          </div>
        </div>

        {/* Status Filter */}
        <div className="flex items-center gap-2 flex-wrap">
          <span className="text-sm text-slate-600 font-medium">Filter:</span>
          {['', 'PendingApproval', 'Approved', 'Rejected', 'Completed'].map((s) => (
            <button
              key={s}
              onClick={() => setStatusFilter(s)}
              className={clsx(
                'px-3 py-1.5 rounded-full text-xs font-medium transition-all',
                statusFilter === s
                  ? 'bg-violet-600 text-white shadow-sm'
                  : 'bg-slate-100 text-slate-600 hover:bg-slate-200',
              )}
            >
              {s || 'All'}
            </button>
          ))}
        </div>

        {/* Data Table */}
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-slate-50 border-b border-slate-100">
                  <th className="text-left px-5 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Type</th>
                  <th className="text-left px-5 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Reason</th>
                  <th className="text-right px-5 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Amount</th>
                  <th className="text-left px-5 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Status</th>
                  <th className="text-left px-5 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Date</th>
                  <th className="text-left px-5 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-50">
                {loading ? (
                  <tr><td colSpan={6} className="px-5 py-16 text-center text-slate-400">Loading transactions...</td></tr>
                ) : transactions.length === 0 ? (
                  <tr><td colSpan={6} className="px-5 py-16 text-center text-slate-400">No transactions found</td></tr>
                ) : (
                  transactions.map((t) => {
                    const TypeIcon = TYPE_ICONS[t.type] || FileText;
                    const badge = STATUS_BADGES[t.approval_status] || STATUS_BADGES.PendingApproval;
                    const BadgeIcon = badge.icon;
                    const isPending = t.approval_status === 'PendingApproval';

                    return (
                      <tr key={t.id} className="hover:bg-slate-50/50 transition-colors">
                        <td className="px-5 py-3">
                          <div className="flex items-center gap-2">
                            <div className="w-8 h-8 rounded-lg bg-slate-100 flex items-center justify-center">
                              <TypeIcon className="w-4 h-4 text-slate-500" />
                            </div>
                            <span className="font-medium text-slate-700">{t.type}</span>
                          </div>
                        </td>
                        <td className="px-5 py-3 text-slate-500 max-w-xs truncate">{t.reason || '—'}</td>
                        <td className="px-5 py-3 text-right font-semibold text-slate-800">
                          PKR {t.amount.toLocaleString()}
                        </td>
                        <td className="px-5 py-3">
                          <span className={clsx('inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium', badge.bg, badge.text)}>
                            <BadgeIcon className="w-3 h-3" />
                            {badge.label}
                          </span>
                        </td>
                        <td className="px-5 py-3 text-slate-400 text-xs">
                          {new Date(t.created_at).toLocaleDateString()}
                        </td>
                        <td className="px-5 py-3">
                          {isPending && (
                            <div className="flex gap-2">
                              <button
                                onClick={() => handleApprove(t.id)}
                                disabled={actioningId === t.id}
                                className={clsx(
                                  'flex items-center justify-center w-8 h-8 rounded-full text-white transition-colors',
                                  actioningId === t.id
                                    ? 'bg-emerald-300 cursor-not-allowed'
                                    : 'bg-emerald-500 hover:bg-emerald-600',
                                )}
                                title="Approve"
                              >
                                {actioningId === t.id ? (
                                  <Clock className="w-4 h-4 animate-spin" />
                                ) : (
                                  <CheckCircle2 className="w-4 h-4" />
                                )}
                              </button>
                              <button
                                onClick={() => handleReject(t.id)}
                                disabled={actioningId === t.id}
                                className={clsx(
                                  'flex items-center justify-center w-8 h-8 rounded-full text-white transition-colors',
                                  actioningId === t.id
                                    ? 'bg-rose-300 cursor-not-allowed'
                                    : 'bg-rose-500 hover:bg-rose-600',
                                )}
                                title="Reject"
                              >
                                {actioningId === t.id ? (
                                  <Clock className="w-4 h-4 animate-spin" />
                                ) : (
                                  <XCircle className="w-4 h-4" />
                                )}
                              </button>
                            </div>
                          )}
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
