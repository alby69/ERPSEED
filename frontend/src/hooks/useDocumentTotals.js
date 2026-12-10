import { useEffect, useState } from 'react';
import { apiFetch } from '../utils';

export const EMPTY_DOCUMENT_TOTALS = Object.freeze({
    subtotal: 0,
    total_discount_amount: 0,
    discount: 0,
    taxable: 0,
    taxable_amount: 0,
    imponibile: 0,
    vat: 0,
    tax_amount: 0,
    iva: 0,
    total: 0,
    total_amount: 0,
    grand_total: 0,
    totale: 0,
    line_totals: []
});

/**
 * Canonical totals are computed by backend `/documents/preview-totals`.
 * Frontend only renders `totals`; it does not recalculate domain amounts.
 */
export default function useDocumentTotals(lines = []) {
    const [totals, setTotals] = useState(EMPTY_DOCUMENT_TOTALS);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const serializedLines = JSON.stringify(Array.isArray(lines) ? lines : []);

    useEffect(() => {
        let cancelled = false;
        const payloadLines = Array.isArray(lines) ? lines : [];

        if (payloadLines.length === 0) {
            setTotals(EMPTY_DOCUMENT_TOTALS);
            setLoading(false);
            setError(null);
            return () => { cancelled = true; };
        }

        const request = async () => {
            setLoading(true);
            setError(null);
            try {
                const response = await apiFetch('/documents/preview-totals', {
                    method: 'POST',
                    body: JSON.stringify({ lines: payloadLines })
                });
                if (!response.ok) {
                    const message = await response.text();
                    throw new Error(message || `HTTP ${response.status}`);
                }
                const result = await response.json();
                if (!cancelled) setTotals(result);
            } catch (err) {
                if (!cancelled) {
                    setError(err.message);
                    setTotals(EMPTY_DOCUMENT_TOTALS);
                }
            } finally {
                if (!cancelled) setLoading(false);
            }
        };

        request();
        return () => { cancelled = true; };
    // serializedLines is the stable dependency; `lines` itself may be a fresh array every render.
    }, [serializedLines]); // eslint-disable-line react-hooks/exhaustive-deps

    return { totals, loading, error };
}

export const formatMoney = (value) => (Number(value) || 0).toFixed(2);
