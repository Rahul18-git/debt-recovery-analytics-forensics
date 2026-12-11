document.addEventListener('DOMContentLoaded', () => {
    // 1. Chart 1: Reported (Raw) vs Deduplicated (Golden) Monthly Recovery
    const ctxTrend = document.getElementById('recoveryTrendChart').getContext('2d');
    new Chart(ctxTrend, {
        type: 'line',
        data: {
            labels: ['Jan 2026', 'Feb 2026', 'Mar 2026', 'Apr 2026', 'May 2026', 'Jun 2026', 'Jul 2026', 'Aug 2026 (MTD)'],
            datasets: [
                {
                    label: 'Reported (Raw) Recovery (Cr)',
                    data: [19.00, 17.39, 19.33, 17.79, 18.69, 17.89, 19.07, 5.00],
                    borderColor: '#ef4444',
                    backgroundColor: 'rgba(239, 68, 68, 0.1)',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    fill: false,
                    tension: 0.3
                },
                {
                    label: 'Clean Golden Recovery (Cr)',
                    data: [17.95, 15.95, 17.17, 15.33, 15.42, 14.58, 14.74, 3.84],
                    borderColor: '#22c55e',
                    backgroundColor: 'rgba(34, 197, 94, 0.15)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.3
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: { color: '#94a3b8', font: { family: 'Inter' } }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.dataset.label + ': ₹' + context.parsed.y + ' Cr';
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: { color: '#212d45' },
                    ticks: { color: '#94a3b8' }
                },
                y: {
                    grid: { color: '#212d45' },
                    ticks: { color: '#94a3b8' },
                    title: { display: true, text: 'Recovery Amount (₹ Cr)', color: '#94a3b8' }
                }
            }
        }
    });

    // 2. Chart 2: Capital Allocation ROI Comparison
    const ctxRoi = document.getElementById('investmentRoiChart').getContext('2d');
    new Chart(ctxRoi, {
        type: 'bar',
        data: {
            labels: [
                '1. Telephony Infra',
                '2. Collection Agents',
                '3. AI Voice Auto',
                '4. Borrower Targeting',
                '5. WhatsApp/Digital',
                '6. Field Ops'
            ],
            datasets: [
                {
                    label: 'Expected Incremental Recovery (₹ Cr/yr)',
                    data: [7.0, 10.0, 29.0, 36.4, 22.0, 16.0],
                    backgroundColor: [
                        'rgba(148, 163, 184, 0.5)',
                        'rgba(239, 68, 68, 0.5)',
                        'rgba(56, 189, 248, 0.8)',
                        'rgba(34, 197, 94, 0.95)',
                        'rgba(168, 85, 247, 0.8)',
                        'rgba(245, 158, 11, 0.6)'
                    ],
                    borderColor: [
                        '#94a3b8',
                        '#ef4444',
                        '#38bdf8',
                        '#22c55e',
                        '#a855f7',
                        '#f59e0b'
                    ],
                    borderWidth: 2,
                    borderRadius: 6
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return 'Incremental Recovery: ₹' + context.parsed.y + ' Cr/yr';
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: { display: false },
                    ticks: { color: '#94a3b8', font: { size: 10 } }
                },
                y: {
                    grid: { color: '#212d45' },
                    ticks: { color: '#94a3b8' },
                    title: { display: true, text: 'Incremental Recovery (₹ Cr/yr)', color: '#94a3b8' }
                }
            }
        }
    });
});
