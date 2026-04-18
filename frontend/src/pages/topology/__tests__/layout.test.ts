import { describe, it, expect } from 'vitest';
import { layoutTree } from '../layout';
import type { Node, Edge } from 'reactflow';

describe('layoutTree', () => {
    it('assigns x/y positions to all nodes', () => {
        const nodes: Node[] = [
            { id: '1', position: { x: 0, y: 0 }, data: {} },
            { id: '2', position: { x: 0, y: 0 }, data: {} },
            { id: '3', position: { x: 0, y: 0 }, data: {} },
        ];
        const edges: Edge[] = [
            { id: 'e1-2', source: '1', target: '2' },
            { id: 'e1-3', source: '1', target: '3' },
        ];

        const result = layoutTree(nodes, edges);

        expect(result).toHaveLength(3);
        result.forEach((n) => {
            expect(typeof n.position.x).toBe('number');
            expect(typeof n.position.y).toBe('number');
            expect(isNaN(n.position.x)).toBe(false);
            expect(isNaN(n.position.y)).toBe(false);
        });
    });

    it('places root higher than children (lower y value in TB direction)', () => {
        const nodes: Node[] = [
            { id: 'root', position: { x: 0, y: 0 }, data: {} },
            { id: 'child', position: { x: 0, y: 0 }, data: {} },
        ];
        const edges: Edge[] = [{ id: 'e', source: 'root', target: 'child' }];

        const result = layoutTree(nodes, edges);
        const byId = Object.fromEntries(result.map((n) => [n.id, n]));

        expect(byId['root'].position.y).toBeLessThan(byId['child'].position.y);
    });

    it('returns empty array for no nodes', () => {
        expect(layoutTree([], [])).toEqual([]);
    });
});
