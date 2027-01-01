---
status: accepted
---

# ADR 0005: Repository roles

**Status**: Accepted on 2026-12-24

---

## Problem Statement

A workspace can run the same check on many repositories. Each check examines one repository. The workspace selects the repositories and reports the outcomes. A template tool likewise renders one project. The workspace registers that project as a member.

**Question**. Which tool performs each step, and which facts must the workspace supply?

---

## Decision Drivers

- **Independence**. A change to a repository check must stay with its owner.
- **Scope**. Each rule must have one owner at the level where the rule applies.
- **Coverage**. Member selection must include declared submodules without a checkout.
- **Reproducibility**. Each installed package, managed file and submodule must have a traceable source.
- **Recovery**. A failed operation on one member must leave the outcomes of other members available.

---

## Considered Options

1. **Workspace ownership**. Stelion implements repository checks, template rendering and operations across members.
2. **Repository ownership**. Architekta performs repository checks and selects the repositories for a run. Copier manages templates.
3. **Ownership by operation**. Each tool implements its own mechanism. Stelion selects members and coordinates operations across them.

---

## Analysis of Options

### Individual Assessment

**Workspace ownership** gives the user one command. A change to a layout rule affects the workspace tool. A separate merge engine would duplicate the template history and conflict handling of Copier.

**Repository ownership** keeps checks with the tool that reads one repository. A workspace would need a second membership rule to run other commands. If the checker selects members by layout, every member needs a layout before discovery.

**Ownership by operation** lets a workspace run a new check through a manifest job. The command owner can change its implementation independently. The workspace must define the arguments and distinguish command failure from findings in a successful report.

### Summary: Comparison by Criteria

High indicates direct support. Medium requires an additional convention. Low leaves a known gap.

| Driver | Workspace ownership | Repository ownership | Ownership by operation |
| --- | --- | --- | --- |
| Independence | Low, shared implementation | Medium, layout determines membership | High, command boundary |
| Scope | Low, repository rules in workspace | Low, selection in repository checker | High, one owner per invariant |
| Coverage | Medium, explicit discovery needed | Low, layout prerequisite | High, declared paths |
| Reproducibility | Low, duplicate template history | Medium, separate workspace inventory | High, native sources |
| Recovery | Medium, separate outcomes needed | Medium, combine results across runs | High, member results |

---

## Conclusions

### Decision

The scope of a rule determines which tool owns it. A workspace can coordinate a check while the rule applies to one repository.

### Final Answers

The first applicable rule decides ownership.

1. The owner of a mechanism implements it. Copier renders and updates a template. Git reads its configuration. Each package installer delivers packages of its own type.
2. A command on one repository retains its owner when a job runs it on many members. Stelion selects the members and collects the outcomes.
3. Stelion owns work that concerns a set of members or a relation between them. Stelion builds the workspace graph and propagates a submodule commit across consumers.
4. Architekta owns the remaining checks on a single repository, including layout, components and repository metadata.

---

## Implications

**Submodule discovery.** The key `discovery.submodules` selects paths that Git reads from `.gitmodules`. A fixed list would miss a newly added member. A marker would miss an uninitialized checkout. The gitlink records each submodule commit. Architekta checks whether the folder serves its declared purpose.

**Shared resources.** An installed resource follows its package installer. A file read from a consumer's tree belongs to the template that renders it. A common repository for all shared resources would group unrelated mechanisms by the number of consumers.

**Implementation status.** Architekta checks the layout. The current command `stelion workspace new` still renders a local template. A separate command registers the project. Under the approved plan, Copier will render and update templates. Stelion will register projects and coordinate work across members.

---

## See Also

### Related Decisions

- [Member providers](member-providers.md) defines how Stelion reads the selected members.
- [Job commands](job-commands.md) defines the command and outcome boundary.
- [Dependency edge schema](dependency-edge-schema.md) distinguishes containment from consumption.

### References and Resources

- [Repository tool roles](https://github.com/esther-poniatowski/geonexus/blob/93411d8767c324c72a0b1cdf0f19ab430e7927f8/docs/_decisions/tool-roles.md#boundaries-of-the-repository-tools) records the ordered ownership rules.
- [Migration decisions](https://github.com/esther-poniatowski/geonexus/blob/f53582f97cb392b6dfd288d7215be95cd074f6c1/_handoff_tool-boundaries.md#L840-L843) records the rejected alternatives and implementation sequence.
- [Submodule tests](../../tests/test_stelion/test_submodules.py) exercise path selection and missing checkouts.

---
