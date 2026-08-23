import dbConnect from '@/lib/db';
import User from '@/models/User';

// Force dynamic rendering to fetch fresh data on every request
export const dynamic = 'force-dynamic';

type DashboardUser = {
  _id: string | { toString(): string };
  name?: string;
  phone?: string;
  pan?: string;
  aadhaar?: string;
  preApprovedLimit?: number;
  currentLoanAmount?: number;
  kycStatus?: string;
  creditHistory?: unknown[];
};

async function getUsers() {
  await dbConnect();
  // Fetch all users sorted by latest credit history date if possible, or just all
  return (await User.find({}).lean()) as DashboardUser[];
}

export default async function Dashboard() {
  const users = await getUsers();

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 p-8 text-black">
      <header className="mb-8">
        <div className="flex items-center gap-4 mb-3">
          <div className="bg-gradient-to-br from-blue-500 to-indigo-600 p-3 rounded-2xl shadow-lg">
            <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
          </div>
          <div>
            <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">Operations Dashboard</h1>
            <p className="text-gray-600 text-lg">Real-time Loan Application Monitoring</p>
          </div>
        </div>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white p-6 rounded-2xl shadow-lg border border-blue-100 hover:shadow-xl transition-all duration-300 transform hover:scale-[1.02] group">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wide">Total Users</h3>
            <div className="bg-blue-100 p-2 rounded-xl group-hover:bg-blue-200 transition-colors">
              <svg className="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
              </svg>
            </div>
          </div>
          <p className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-blue-400 bg-clip-text text-transparent">{users.length}</p>
          <p className="text-xs text-gray-500 mt-2">Total registered customers</p>
        </div>
        <div className="bg-white p-6 rounded-2xl shadow-lg border border-green-100 hover:shadow-xl transition-all duration-300 transform hover:scale-[1.02] group">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wide">Active Loans</h3>
            <div className="bg-green-100 p-2 rounded-xl group-hover:bg-green-200 transition-colors">
              <svg className="w-5 h-5 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </div>
          <p className="text-4xl font-bold bg-gradient-to-r from-green-600 to-green-400 bg-clip-text text-transparent">
            {users.reduce(
              (acc: number, user: DashboardUser) =>
                acc + (user.creditHistory?.length || 0),
              0
            )}
          </p>
          <p className="text-xs text-gray-500 mt-2">Currently active applications</p>
        </div>
        <div className="bg-white p-6 rounded-2xl shadow-lg border border-purple-100 hover:shadow-xl transition-all duration-300 transform hover:scale-[1.02] group">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wide">Total Disbursed</h3>
            <div className="bg-purple-100 p-2 rounded-xl group-hover:bg-purple-200 transition-colors">
              <svg className="w-5 h-5 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </div>
          <p className="text-4xl font-bold bg-gradient-to-r from-purple-600 to-purple-400 bg-clip-text text-transparent">
            ₹{users
              .reduce(
                (acc: number, user: DashboardUser) =>
                  acc + (user.currentLoanAmount || 0),
                0
              )
              .toLocaleString()}
          </p>
          <p className="text-xs text-gray-500 mt-2">Total amount disbursed</p>
        </div>
      </div>

      <div className="bg-white rounded-2xl shadow-xl border border-gray-200 overflow-hidden">
        <div className="bg-gradient-to-r from-blue-500 to-indigo-600 p-6">
          <div className="flex items-center gap-3">
            <div className="bg-white/20 p-2 rounded-xl backdrop-blur-sm">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
            </div>
            <div>
              <h2 className="text-xl font-bold text-white">Customer Applications</h2>
              <p className="text-blue-100 text-sm">Complete credit history and loan details</p>
            </div>
          </div>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left table-fixed">
            <colgroup>
              <col className="w-[18%]" />
              <col className="w-[13%]" />
              <col className="w-[11%]" />
              <col className="w-[13%]" />
              <col className="w-[12%]" />
              <col className="w-[11%]" />
              <col className="w-[12%]" />
              <col className="w-[10%]" />
            </colgroup>
            <thead className="bg-gradient-to-r from-gray-50 to-gray-100 text-gray-600 text-sm">
              <tr>
                <th className="p-4 font-semibold text-left">Customer</th>
                <th className="p-4 font-semibold text-left">Phone</th>
                <th className="p-4 font-semibold text-center">PAN</th>
                <th className="p-4 font-semibold text-center">Aadhaar</th>
                <th className="p-4 font-semibold text-right">Pre-Approved</th>
                <th className="p-4 font-semibold text-right">Current Loan</th>
                <th className="p-4 font-semibold text-right">Available</th>
                <th className="p-4 font-semibold text-center">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {users.map((user: DashboardUser) => {
                const preApprovedLimit = user.preApprovedLimit || 0;
                const currentLoanAmount = user.currentLoanAmount || 0;
                const availableLimit = preApprovedLimit - currentLoanAmount;
                const kycStatus = user.kycStatus || "-";
                return (
                  <tr key={String(user._id)} className="hover:bg-blue-50 transition-all duration-200 border-b border-gray-100 last:border-0">
                    <td className="p-4 text-left">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 flex-shrink-0 rounded-full bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center text-white font-semibold shadow-md">
                          {(user.name || "U")[0].toUpperCase()}
                        </div>
                        <span className="font-semibold text-gray-900 truncate">{user.name || "-"}</span>
                      </div>
                    </td>
                    <td className="p-4 text-left">
                      <div className="flex items-center gap-2 text-gray-600 text-sm">
                        <svg className="w-4 h-4 flex-shrink-0 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
                        </svg>
                        <span className="truncate">{user.phone || "-"}</span>
                      </div>
                    </td>
                    <td className="p-4 text-center">
                      <span className="inline-block px-2 py-1 text-gray-700 font-mono text-xs bg-gray-50 rounded-lg border border-gray-200">
                        {user.pan || '-'}
                      </span>
                    </td>
                    <td className="p-4 text-center">
                      <span className="inline-block px-2 py-1 text-gray-700 font-mono text-xs bg-gray-50 rounded-lg border border-gray-200">
                        {user.aadhaar || '-'}
                      </span>
                    </td>
                    <td className="p-4 text-right font-semibold text-blue-600 whitespace-nowrap">
                      ₹{preApprovedLimit.toLocaleString()}
                    </td>
                    <td className="p-4 text-right font-semibold text-red-600 whitespace-nowrap">
                      ₹{currentLoanAmount.toLocaleString()}
                    </td>
                    <td className="p-4 text-right font-semibold text-green-600 whitespace-nowrap">
                      ₹{availableLimit.toLocaleString()}
                    </td>
                    <td className="p-4 text-center">
                      <span className={`px-3 py-1.5 rounded-full text-xs font-semibold inline-flex items-center justify-center gap-1 whitespace-nowrap ${kycStatus === 'VERIFIED' ? 'bg-green-100 text-green-700 border border-green-200' : 'bg-yellow-100 text-yellow-700 border border-yellow-200'
                        }`}>
                        {kycStatus === 'VERIFIED' && (
                          <svg className="w-3 h-3 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                            <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                          </svg>
                        )}
                        {kycStatus}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
