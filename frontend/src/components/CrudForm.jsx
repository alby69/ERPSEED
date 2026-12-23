/**
 * CrudForm - Form for create/edit operations
 */
import { useState } from 'react';
import { Form, Input, Select, InputNumber, DatePicker, Radio, Switch, Upload } from 'antd';
import { PlusOutlined, EditOutlined, SaveOutlined, DeleteOutlined } from '@ant-design/icons';
import { useMutation, useQueryClient } from '@tanstack/react-query';

const FormCrud = ({    formFields,
    initialData,
    onSave,
    onCancel,
    isEdit,
    entityId,
    createMutation,
    updateMutation,
}) => {
    const [form] = Form.useForm();
    const [isSaving, setIsSaving] = useState(false);
    const queryClient = useQueryClient();
    
    const handleSave = async (values) => {
        setIsSaving(true);
        try {
            if (isEdit && entityId) {
                await updateMutation.mutateAsync({ id: entityId, payload: values });
            } else {
                await createMutation.mutateAsync(values);
            }
            setIsSaving(false);
            onSave?.();
            onCancel?.();
        } catch (error) {
            setIsSaving(false);
            throw error;
        }
    };
    
    const handleCancel = () => {
        setIsSaving(false);
        onCancel?.();
    };
    
    return (
        <Form
            form={form}
            onFinish={handleSave}
            onFinishFailed={setIsSaving(false)}
            initialValues={initialData}
        >
            {formFields.map((field) => (
                <Form.Item key={field.name} label={field.label || field.name}>
                    {field.type === 'tags' && (
                        <Tag.Input
                            data={field.data || []}
                            onChange={field.onChange || ((tags) => form.setFieldsValue({ [field.name]: tags }))}
                        />
                    )}
                    {field.type === 'lines' && (
                        // Lines form field
                        <div>
                            <Button type="primary" onClick={() => form.setFieldsValue({ [field.name]: [...(form.getFieldValue(field.name) || [])] })}>
                                Aggiungi riga
                            </Button>
                        </div>
                    )}
                    {field.type === 'tags' && (
                        <Tag
                            value={form.getFieldValue(field.name) || []}
                            onChange={form.setFieldsValue({ [field.name]: [...] })}
                            placeholder="Seleziona tag"
                        />
                    )}
                    {field.type === 'upload' && (
                        <Upload.Dragger>
                            <div className="ant-uploader-body">
                                <p>Trascina file qui o <a>seleziona</a></p>
                            </div>
                        </Upload.Dragger>
                    )}
                    {field.type === 'datepicker' && (
                        <DatePicker.RangePicker
                            placeholder={['Data inizio', 'Data fine']}
                            onChange={(values) => form.setFieldsValue({
                                ...form.getFieldValue(field.name),
                                [field.name.leftValue]: values[0],
                                [field.name.rightValue]: values[1]
                            })}
                        />
                    )}
                    {field.type === 'select' && (
                        <Select
                            field={form.getFieldValue(field.name)}
                            options={field.options || []}
                            onChange={(value) => form.setFieldsValue({ [field.name]: value })}
                        />
                    )}
                    {field.type === 'radio' && (
                        <Radio.Group
                            options={field.options || []}
                            onChange={(value) => form.setFieldsValue({ [field.name]: value })}
                        />
                    )}
                    {field.type === 'switch' && (
                        <Switch
                            checked={form.getFieldValue(field.name)}
                            onChange={(e) => form.setFieldsValue({ [field.name]: e.target.checked })}
                        />
                    )}
                    {field.type === 'number' && (
                        <InputNumber
                            placeholder={field.placeholder}
                            onChange={(e) => form.setFieldsValue({ [field.name]: Number(e.target.value) })}
                        />
                    )}
                    {field.type === 'textarea' && (
                        <TextArea
                            placeholder={field.placeholder}
                            onChange={(e) => form.setFieldsValue({ [field.name]: e.target.value })}
                        />
                    )}
                    {field.type === 'checkbox' && (
                        <Switch
                            checked={form.getFieldValue(field.name)}
                            onChange={(e) => form.setFieldsValue({ [field.name]: e.target.checked })}
                        />
                    )}
                    <Input
                        placeholder={field.placeholder}
                        onChange={(e) => form.setFieldsValue({ [field.name]: e.target.value })}
                    />
                </Form.Item>
            ))}
            <Form.Item>
                <Button type="primary" htmlType="submit" disabled={isSaving}>
                    {isEdit ? 'Salva modifiche' : 'Crea'}
                </Button>
                <Button onClick={handleCancel}>Annulla</Button>
            </Form.Item>
        </Form>
    );
};

export default FormCrud;