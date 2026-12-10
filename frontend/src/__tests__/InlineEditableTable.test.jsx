import React from 'react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import InlineEditableTable, { orderLineSchema } from '@/components/ui/InlineEditableTable';
import { apiFetch } from '@/utils';

vi.mock('@/utils', () => ({ apiFetch: vi.fn() }));

Object.defineProperty(window, 'matchMedia', {
    writable: true,
    value: vi.fn().mockImplementation(query => ({
        matches: false,
        media: query,
        onchange: null,
        addListener: vi.fn(),
        removeListener: vi.fn(),
        addEventListener: vi.fn(),
        removeEventListener: vi.fn(),
        dispatchEvent: vi.fn(),
    })),
});

const documentTotals = (overrides = {}) => ({
    subtotal: 200,
    total_discount_amount: 20,
    discount: 20,
    taxable: 180,
    taxable_amount: 180,
    imponibile: 180,
    vat: 39.6,
    tax_amount: 39.6,
    iva: 39.6,
    total: 219.6,
    total_amount: 219.6,
    grand_total: 219.6,
    totale: 219.6,
    line_totals: [{ total_price: 180, total: 219.6 }],
    ...overrides
});

beforeEach(() => {
    apiFetch.mockReset();
    apiFetch.mockImplementation(async (endpoint) => {
        if (endpoint === '/documents/preview-totals') {
            return { ok: true, json: async () => documentTotals(), text: async () => '' };
        }
        return { ok: true, json: async () => ({ items: [] }), text: async () => '' };
    });
});

describe('InlineEditableTable Component', () => {
    it('renders empty table and total summary', () => {
        render(<InlineEditableTable value={[]} />);
        expect(screen.getByText(/Totale Ordine/i)).toBeDefined();
        const zeros = screen.getAllByText(/€ 0.00/i);
        expect(zeros.length).toBeGreaterThan(0);
    });

    it('triggers onChange when add line button is clicked', () => {
        const handleChange = vi.fn();
        render(<InlineEditableTable value={[]} onChange={handleChange} />);

        const addBtn = screen.getByRole('button', { name: /Aggiungi Riga/i });
        fireEvent.click(addBtn);

        expect(handleChange).toHaveBeenCalledTimes(1);
        const newLines = handleChange.mock.calls[0][0];
        expect(newLines.length).toBe(1);
        expect(newLines[0].quantity).toBe(1);
        expect(newLines[0].total_price).toBeUndefined();
    });

    it('renders canonical backend totals without recalculating in frontend', async () => {
        const lines = [
            {
                id: 1,
                product_id: 10,
                description: 'Prodotto Test',
                quantity: 2,
                unit_price: 100,
                discount_percent: 10,
                total_price: 999
            }
        ];
        render(<InlineEditableTable value={lines} />);

        expect(screen.getByDisplayValue('Prodotto Test')).toBeDefined();
        await waitFor(() => expect(screen.getByText('€ 180.00')).toBeDefined());
        expect(screen.getByText(/Sconto Totale: -€ 20.00/i)).toBeDefined();
        expect(screen.getByText(/Imponibile: € 180.00/i)).toBeDefined();
        expect(screen.getByText(/IVA: € 39.60/i)).toBeDefined();
        expect(screen.getByText(/Totale Ordine.*€ 219.60/i)).toBeDefined();

        const totalsCall = apiFetch.mock.calls.find(([endpoint]) => endpoint === '/documents/preview-totals');
        expect(JSON.parse(totalsCall[1].body)).toEqual({ lines });
    });

    it('uses backend, not local arithmetic, when backend returns a different total', async () => {
        apiFetch.mockImplementation(async (endpoint) => {
            if (endpoint === '/documents/preview-totals') {
                return {
                    ok: true,
                    json: async () => documentTotals({ taxable: 999.99, total: 999.99, line_totals: [{ total_price: 999.99 }] }),
                    text: async () => ''
                };
            }
            return { ok: true, json: async () => ({ items: [] }), text: async () => '' };
        });

        render(<InlineEditableTable value={[{ id: 1, quantity: 2, unit_price: 100, discount_percent: 10 }]} />);
        await waitFor(() => expect(screen.getByText('€ 999.99')).toBeDefined());
    });

    it('validates line items using Zod schema', () => {
        const validLine = { quantity: 5, unit_price: 25.5, discount_percent: 10 };
        expect(orderLineSchema.safeParse(validLine).success).toBe(true);

        expect(orderLineSchema.safeParse({ ...validLine, quantity: -1 }).success).toBe(false);
        expect(orderLineSchema.safeParse({ ...validLine, unit_price: -1 }).success).toBe(false);
        expect(orderLineSchema.safeParse({ ...validLine, discount_percent: 150 }).success).toBe(false);
    });
});
