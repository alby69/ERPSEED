/**
 * CrudToolbar - Toolbar with actions, search, filters
 */
import { useState, useMemo } from 'react';
import { Input, Button, Space, Select, Tag, Space } from 'antd';
import { ChevronDownOutlined, SearchOutlined } from '@ant-design/icons';

const { Option } = Select;
const { TextArea } = Input;

const CrudToolbar = ({ 
    apiPath, 
    columns, 
    filters, 
    setFilters, 
    searchValue, 
    setSearchValue,
    searchField,
    setSearchField,
    onSearch,
    onClearSearch,
    onSortChange,
    viewMode,
    setViewMode,
    data,
    pagination,
    breadcrumbs,
    createItem,
    canCreate,
    canEdit,
    canDelete,
    onViewModeChange
}) => {
    const [searchInput, setSearchInput] = useState(searchValue || '');
    
    const columnsForSearch = useMemo(() => {
        return columns?.filter(col => col.searchable !== false) || [];
    }, [columns]);

    const searchableColumns = useMemo(() => {
        return columnsForSearch.map(col => ({
            label: col.title || col.dataIndex || col.key || col.name || '',
            value: col.accessor || col.dataIndex || col.key || col.name || ''
        }));
    }, [columnsForSearch]);

    return (
        <div className="antinex-crud-toolbar">
            <Space direction="horizontal" size="middle">
                {/* Breadcrumbs */}
                {breadcrumbs.map((breadcrumb, index) => (
                    <Space key={index} style={{ marginRight: 8 }}>
                        {index > 0 ? <Space /> : null}
                        {breadcrumb.title}
                    </Space>
                ))}
                
                {/* Search */}
                <Space style={{ flex: 1 }}>
                    <Input
                        placeholder="Cerca..."
                        value={searchInput}
                        onChange={(e) => onSearch(e.target.value)}
                        showSearch
                        style={{ width: 'auto' }}
                    >
                        <SearchOutlined />
                    </Input>
                </Space>
                
                {/* Actions */}
                <Space>
                    {canCreate && (
                        <Button type="primary" onClick={() => createItem?.()}>
                            <PlusOutlined /> Nuova
                        </Button>
                    )}
                    {canEdit && (
                        <Button onClick={() => setViewMode('form')}>Modifica</Button>
                    )}
                    {canDelete && (
                        <Button danger onClick={() => bulkDeleteItem?.(selectedIds)}>
                            <TrashOutlined /> Elimina
                        </Button>
                    )}
                </Space>
            </Space>
        </div>
    );
};

export default CrudToolbar;