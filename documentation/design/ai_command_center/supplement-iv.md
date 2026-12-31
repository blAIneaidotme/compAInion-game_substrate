# CGS / CICS Supplemental Development Handoff IV
## Visual Design References and Interface Refinements

### 1. Visual Reference Adoption

Two primary visual design references have now been produced:

- `CGS Tactical Party Commands.webp`
- `CGS Fantasy Party Voice Interface.webp`

These images establish the intended visual direction for the CompAInion Game Substrate tactical interface, HUD, and future unified communication experience.

Review both images in detail before making significant interface design decisions.

Preserve the original images within the CGS repository's appropriate documentation or design directory.

If no suitable directory exists, the proposed location is:

`documentation/design/ai_command_center/visual_references/`

Reconcile this location with the existing repository organization.

If the images are not already accessible locally, identify their absence and request them from the user rather than generating replacements.

These are conceptual implementation references, not screenshots of existing functionality.

### 2. Development Authorization

The two existing visual references are sufficient to proceed with the controller-first implementation objective established in the preceding three handoffs.

Do not delay development pending additional visual references.

Additional Command Center screens and configuration designs may be supplied as development progresses.

Preserve the visual design language established by these images while allowing practical adjustments required by the actual implementation environment.

### 3. Visual Design Direction

Maintain the following characteristics:

- Dark navy translucent interface panels.
- Restrained blue selection highlights.
- Readable, high-contrast typography.
- Clear functional iconography.
- Consistent controller prompts.
- Modest panel borders and corner rounding.
- Recognizable radial command categories.
- Minimal obstruction of the gameplay environment.
- Consistent visual treatment across all CGS-supported games.

Avoid unnecessary decorative effects, excessive animation, and computationally expensive visual treatments.

Prioritize usability and performance on handheld gaming hardware, including the Steam Deck.

### 4. Tactical Radial Interface

Use `CGS Tactical Party Commands.webp` as the primary visual reference for the radial command system.

Preserve the eight principal command categories:

- Formations
- Behavior
- Combat
- Defense
- Recovery
- Movement
- Companions
- Communication

Maintain the central Party Commands indicator.

Provide clear controller navigation, selection, cancellation, and access to the full AI Command Center.

The proposed four-shoulder-control activation combination remains subject to native game compatibility testing.

Do not execute commands merely because they are highlighted.

All executable commands must use the established governed command registry.

Unavailable and unimplemented capabilities must remain non-executable.

### 5. Modular HUD Architecture

Use `CGS Fantasy Party Voice Interface.webp` as the primary visual reference for the expanded gameplay HUD.

Do not implement the HUD as one permanently fixed collection of panels.

Instead, establish independently configurable HUD components.

Potential components include:

- Companion status.
- Formation status.
- Voice activity.
- Communication status.
- Active tactical orders.
- Command execution feedback.
- Recovery status.
- Gameplay warnings.
- Controller hints.
- Companion dialogue subtitles.
- Runtime availability indicators.

Each component should eventually support independent:

- Visibility.
- Position.
- Scale.
- Opacity.
- Automatic fading.
- Display conditions.

Where these capabilities cannot be implemented during the current phase, establish appropriate architectural placeholders.

HUD configuration must eventually be accessible through the controller-operated Command Center.

### 6. HUD Display Profiles

Establish architectural support for configurable HUD display profiles.

Proposed profiles include:

**Minimal**

Displays essential companion information, important warnings, and temporary command feedback.

**Standard**

Displays companion status, current formation, and relevant tactical information.

**Expanded**

Displays detailed companion information, voice activity, communication status, and additional gameplay information.

**Custom**

Allows the player to independently configure HUD components.

The expanded voice interface reference illustrates the Expanded profile rather than a mandatory permanent gameplay layout.

Players must not be required to display every available HUD component.

### 7. Contextual Visibility and Automatic Fading

Avoid unnecessary permanent screen clutter.

Provide architectural support for contextual visibility.

Examples:

- Controller activation hints fade after inactivity.
- Voice activity indicators appear when a companion speaks.
- Command confirmations appear temporarily.
- Companion subtitles disappear after the associated dialogue.
- Recovery indicators appear when recovery is relevant.
- Detailed tactical information becomes visible when requested.

Essential warnings must remain sufficiently visible.

Automatic fading must not conceal critical execution failures or important governance notifications.

### 8. Unified Voice and Text Communication

The unified communication image establishes an additional future architectural requirement.

CGS should support one logical conversation across multiple communication channels.

An AI companion should generate a single canonical response that may be distributed through:

- Native in-game party chat.
- Local speech synthesis.
- Companion dialogue subtitles.
- Authorized external voice communication adapters.
- Other configured communication channels.

Do not independently generate different responses for the voice and text channels.

The same companion identity and message content should be maintained across enabled outputs.

Player microphone input may optionally be transcribed into in-game chat.

Player speech mirroring must be independently configurable and must not automatically expose private microphone conversations to other players.

Voice and text interactions should share governed conversational context.

Prevent duplicate messages, audio feedback loops, and mirrored messages being interpreted as new player commands.

Natural conversation must remain separate from tactical execution authorization.

### 9. Native Game Chat Integration

Prefer integration with the game's existing communication channels wherever technically feasible.

For FFXI, investigate appropriate mechanisms for delivering companion dialogue through native party chat.

Reconcile differences between native Trust companions and headless player-character companions.

Do not assume that all companion types possess identical communication capabilities.

If native integration is unavailable or impractical, support a CGS communication overlay as a fallback.

Avoid unnecessarily duplicating the game's native chat interface.

### 10. Voice Activity Presentation

The expanded communication HUD illustrates a complete party voice activity panel.

Provide architectural support for alternative presentation modes:

- Full party voice roster.
- Active speaker only.
- Companion status panel voice indicators.
- In-world speaker indicators.
- Temporary dialogue subtitles.
- Hidden voice activity interface.

The player should eventually be able to select these independently.

Do not require a permanently visible voice roster.

### 11. Game Adapter Independence

The CGS interface must remain game-independent.

The visual identity, controller navigation, Command Center organization, and governance presentation should remain recognizable across supported games.

Game-specific adapters should determine:

- Available commands.
- Supported formations.
- Native communication capabilities.
- Companion status information.
- Resource terminology.
- Gameplay restrictions.
- Available execution mechanisms.

Do not hardcode FFXI-specific terminology or mechanics into the shared interface architecture.

For example, FFXI may display formation spacing in yalms, while another game may use different distance units.

### 12. Implementation Priorities

The preceding controller-first development priorities remain in effect.

Immediate implementation should focus on:

1. Controller integration and native binding preservation.
2. Tactical radial command interface.
3. AI Command Center foundation.
4. Modular HUD architecture.
5. Integration of existing governed capabilities.
6. Accurate capability status presentation.
7. Knowledge and communication configuration placeholders.

Preserve the existing verified voice integration.

Advanced synchronized conversation, conversational intelligence, personality development, and external voice platform integration remain future implementation objectives.

Do not prematurely build these subsystems during the current controller-first phase.

Do not begin RAG database implementation.

### 13. Verification Requirements

During implementation, evaluate:

- Readability at Steam Deck native resolution.
- Readability at conventional desktop and television resolutions.
- Controller-only operation.
- Native game input preservation.
- Interface responsiveness.
- HUD obstruction.
- Rendering overhead.
- CPU and memory overhead.
- Desktop Mode compatibility.
- Gaming Mode compatibility.
- Correct focus management.
- Safe cancellation.
- Governed command execution.

Use the isolated development environment for live validation.

Do not modify the existing functional gameplay server unnecessarily.

Document limitations, unsuccessful tests, and unverified capabilities accurately.

### 14. Preservation of Design Intent

Preserve the two supplied images and this supplemental handoff as permanent design references.

Document any significant implementation deviations from the visual references and explain the technical or usability reasons for those deviations.

Do not treat every decorative element in the images as a mandatory implementation requirement.

The objective is a practical, functional interface that preserves the design intent.

**The controller is how the player leads the party.**

**The AI Command Center is how the player governs the party.**

**The HUD is how the player maintains awareness of the party.**

**Conversation is how the player gets to know the party.**

Continue from the existing development checkpoint and proceed with the authorized controller-first implementation.
