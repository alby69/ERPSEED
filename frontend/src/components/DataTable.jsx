/**
 * DataTable - Table display for CRUD items
 */
import { useMemo } from 'react';
import { Table, Space, Button } from 'antd';
import { EditOutlined, DeleteOutlined, EyeOutlined } from '@ant-design/icons';
import { useNavigation } from 'react-router-dom';

const DataTable = ({ columns, data, onRow, selectedIds, setSelectedIds, onSelectAll }) => {
    const [selectedRowKeys, setSelectedRowKeys] = useState(selectedIds || []);
    
    const renderRow = useMemo(() => {
        return ({
            rowKey: 'id',
            onRow,
            onSelect: (e, record) => {
                setSelectedRowKeys(prev => {
                    if (selectedRowKeys.includes(record.id)) {
                        return prev.filter(id => id !== record.id);
                    } else {
                        return [...prev, record.id];
                    }
                });
                onSelect?.(e, record);
            },
            selections: selectedRowKeys,
        });
    }, [selectedIds, data, onSelect]);
    
    return (
        <Table
            dataSource={data}
            columns={columns}
            scroll={{ x: false, y: 500 }}
            rowKey="id"
            onSelectAll={onSelectAll}
            selectedRowKeys={selectedRowKeys}
            onChange={setSelectedRowKeys}
        />
    );
};

export default DataTable;