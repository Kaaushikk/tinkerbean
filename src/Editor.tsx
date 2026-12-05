import Editor, {loader} from '@monaco-editor/react';
import * as monaco from 'monaco-editor/esm/vs/editor/editor.api';
import 'monaco-editor/esm/vs/basic-languages/python/python.contribution';
import EditorWorker from 'monaco-editor/esm/vs/editor/editor.worker?worker';
import {useAppearance} from './appearance';

self.MonacoEnvironment = {getWorker: () => new EditorWorker()};
loader.config({monaco});
monaco.editor.defineTheme('tinkerbean', {
  base: 'vs', inherit: true,
  rules: [{token: 'comment', foreground: '8A9182', fontStyle: 'italic'}, {token: 'string', foreground: '63834F'}, {token: 'keyword', foreground: 'A66B7A'}, {token: 'number', foreground: 'BA8450'}],
  colors: {'editor.background': '#FFFEFA', 'editor.foreground': '#3F493C', 'editorLineNumber.foreground': '#B7BAAE', 'editor.lineHighlightBackground': '#F5F5EC', 'editor.selectionBackground': '#DDE8CD', 'editorCursor.foreground': '#486347'},
});
monaco.editor.defineTheme('tinkerbean-dark', {
  base: 'vs-dark', inherit: true,
  rules: [{token: 'comment', foreground: 'A8B79A', fontStyle: 'italic'}, {token: 'string', foreground: 'B6D596'}, {token: 'keyword', foreground: 'DEB3CA'}, {token: 'number', foreground: 'E5C08C'}],
  colors: {'editor.background': '#202A23', 'editor.foreground': '#E9EDDE', 'editorLineNumber.foreground': '#9DAE90', 'editor.lineHighlightBackground': '#29372C', 'editor.selectionBackground': '#435F37', 'editorCursor.foreground': '#BBDB9D', 'editorWidget.background': '#29372C', 'editorWidget.border': '#43523F'},
});
export default function CodeEditor({value, onChange}: {value: string; onChange: (value: string) => void}) {
  const {theme} = useAppearance();
  return <Editor height="270px" language="python" theme={theme === 'dark' ? 'tinkerbean-dark' : 'tinkerbean'} value={value} onChange={v => onChange(v || '')}
    loading={<div className="editor-loading">Getting your little workspace ready…</div>}
    options={{fontSize: 15, fontFamily: 'Consolas, monospace', lineHeight: 26, minimap: {enabled: false}, scrollBeyondLastLine: false,
      padding: {top: 20, bottom: 16}, lineNumbersMinChars: 3, renderLineHighlight: 'none', overviewRulerLanes: 0,
      automaticLayout: true, tabSize: 4, insertSpaces: true, wordWrap: 'on', quickSuggestions: false, suggestOnTriggerCharacters: false,
      stickyScroll: {enabled: false}, ariaLabel: 'Python code editor'}}/>;
}
