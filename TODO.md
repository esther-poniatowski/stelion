# Stelion task list

- [ ] Admit the condition `when: {index_type: T}` on a kind of folder, true when the type of the index of the folder, read through `Repository.index_type` of `anagraphe-read`, is `T`. The type comes from Anagraphe, which resolves it from the location of the index as well as from its key, as [ADR 0014 of Anagraphe](https://github.com/esther-poniatowski/anagraphe/blob/main/docs/adr/0014-index-type-scope.md) decides. Waits for that reader
- [ ] Read the key that holds the role of a file through `Repository.field_key("role")` of `anagraphe-read`, and retire the key `metadata.role` of the layout format, which no release has published. Waits for that reader
