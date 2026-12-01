# Каталог категорий: что искать и что считать кейсом

Справочник для агентов сканирования. Для каждой категории: шаблоны поиска, признаки сильного кейса, что пропускать. Регэкспы — для `rg -n`, путь подставляется по месту.

Сильный кейс — в первую очередь удачное решение, которое стоит разобрать и повторить; в списках «Сильный кейс» таких большинство. Антипаттерн попадает в отчёт только при реальном последствии, с пометкой «проблема» и вариантом «как надо».

Общие исключения из поиска: `-g '!**/{build,target,generated,node_modules,dist,out,.venv}/**'`.

---

## 1. Исключения

**Ищи:**
```bash
rg -n 'extends (RuntimeException|Exception|Error)|class \w+Exception' -g '*.java'
rg -n '@ControllerAdvice|@ExceptionHandler|ProblemDetail|ResponseStatusException' -g '*.java'
rg -n 'catch \(|try \(|addSuppressed|getSuppressed|printStackTrace' -g '*.java'
rg -n 'rollbackFor|noRollbackFor|@Transactional' -g '*.java'
rg -n 'InterruptedException|ExecutionException|CompletionException|UncheckedIOException' -g '*.java'
rg -n 'throw new (IllegalStateException|UnsupportedOperationException|IllegalArgumentException)' -g '*.java'
```

**Сильный кейс:** своя иерархия и её границы (что бизнес, что инфраструктура); трансляция исключений между слоями; `@ControllerAdvice` с единым контрактом ошибок; чекед/анчекд и почему выбран именно такой; потеря `cause` при обёртке; `catch` с логом без rethrow; `try-with-resources` с кастомным `AutoCloseable`; `InterruptedException` без восстановления флага; `@Transactional` без `rollbackFor` на чекед-исключении; retry, который срабатывает не на тот тип.

**Пропускай:** одиночные `throw new IllegalArgumentException` в валидации, пустые `catch`, `e.printStackTrace()` без контекста.

---

## 2. Коллекции, generics, streams

**Ищи:**
```bash
rg -n 'Comparator|Comparable|TreeMap|TreeSet|LinkedHashMap|EnumMap|EnumSet|WeakHashMap|ArrayDeque|PriorityQueue' -g '*.java'
rg -n 'ConcurrentHashMap|CopyOnWriteArrayList|Collections\.(unmodifiable|synchronized|empty)|List\.of|Map\.of|Set\.of' -g '*.java'
rg -n 'computeIfAbsent|putIfAbsent|merge\(|removeEldestEntry|subList|Arrays\.asList' -g '*.java'
rg -n 'Collectors\.(toMap|groupingBy|partitioningBy|flatMapping|teeing)|\.stream\(\)|parallelStream' -g '*.java'
rg -n 'equals\(|hashCode\(|@EqualsAndHashCode|record \w+\(' -g '*.java'
rg -n '<\? extends|<\? super|TypeReference|Class<' -g '*.java'
```

**Сильный кейс:** `Collectors.toMap` без merge-функции и реальный риск дубликатов; `Arrays.asList` фиксированного размера; `subList` как view и утечка памяти; `LinkedHashMap` как LRU-кеш; `EnumMap` в горячем пути; `ConcurrentHashMap.computeIfAbsent` с рекурсией; `equals/hashCode` у сущности; мутабельный ключ в `HashMap`; immutable-коллекции в API; `Stream` с побочным эффектом; `parallelStream` на маленьких данных; `Optional` в полях и параметрах.

**Пропускай:** `list.forEach(System.out::println)`, маппинг один-в-один.

---

## 3. Конкурентность

**Ищи:**
```bash
rg -n 'synchronized|volatile|Atomic(Integer|Long|Boolean|Reference)|LongAdder|ThreadLocal' -g '*.java'
rg -n 'ExecutorService|ThreadPoolExecutor|ForkJoinPool|ScheduledExecutorService|Executors\.' -g '*.java'
rg -n 'CompletableFuture|Future<|CompletionStage|thenCompose|thenApply|allOf|anyOf' -g '*.java'
rg -n 'ReentrantLock|ReadWriteLock|StampedLock|Semaphore|CountDownLatch|CyclicBarrier|Phaser' -g '*.java'
rg -n 'Thread\.ofVirtual|Executors\.newVirtualThreadPerTaskExecutor|@Async|TaskExecutor' -g '*.java'
rg -n 'SimpleDateFormat|DateTimeFormatter|ConcurrentModificationException' -g '*.java'
```

**Сильный кейс:** размер пула и очередь (и что будет при переполнении); политика отказа; `ThreadLocal` без очистки в пуле; проброс MDC/SecurityContext в async; `thenApply` вместо `thenCompose`; отсутствие `shutdown`; deadlock через порядок блокировок; double-checked locking; общий `SimpleDateFormat`; виртуальные потоки и `synchronized`/pinning; идемпотентность задач при повторе.

**Пропускай:** `synchronized` на геттере без использования, `AtomicInteger` как счётчик в одном потоке.

---

## 4. Алгоритмы и структуры данных

Здесь поиск по паттернам слабый — читать плотные сервисы и утилиты.

**Ищи:**
```bash
rg --files -g '*Service.java' -g '*Util*.java' -g '*Solver*.java' -g '*Algorithm*.java' -g '*Calculator*.java' -g '*Engine*.java' -g '*Matcher*.java' -g '*Parser*.java'
rg -n 'while \(|for \(' -g '*Service.java' -g '*Util*.java' | wc -l   # взять файлы с наибольшей плотностью
rg -n 'PriorityQueue|Deque|Queue<|Stack<|visited|memo|dp\[|binarySearch|sort\(' -g '*.java'
rg -n 'Haversine|haversine|Levenshtein|levenshtein|elo|Elo|rating|score|tokenBucket|rateLimit' -g '*.java'
```

**Сильный кейс:** обход графа с состоянием посещений; ДП с мемоизацией; бинарный поиск по ответу; интервалы и слияние; жадный выбор с доказательством; сортировка с кастомным компаратором и его контрактом; rating/ELO; matchmaking; парсинг доменного формата (PGN, нотация, DSL); rate limiter (token bucket); геометрия (Haversine); дедупликация и хеширование; union-find. В доменном проекте — самый алгоритмически плотный класс.

**Пропускай:** перебор списка ради фильтра, `StringBuilder` без причины, сортировку ради сортировки.

---

## 5. Паттерны и архитектура

**Ищи:**
```bash
rg -n 'interface \w+(Strategy|Handler|Processor|Resolver|Converter|Mapper|Factory|Policy|Listener)' -g '*.java'
rg -n 'Map<String, \w+>.*(handlers|strategies|processors)|@Qualifier|List<\w+>.*(handlers|strategies)' -g '*.java'
rg -n 'class \w+Factory|@Builder|\.builder\(\)|abstract class \w+' -g '*.java'
rg -n 'ApplicationEventPublisher|@EventListener|@TransactionalEventListener' -g '*.java'
rg -n 'FilterChain|implements Filter|OncePerRequestFilter|addFilter' -g '*.java'
rg -n '@Aspect|@Around|@Pointcut|@Around\(' -g '*.java'
rg -n 'Specification|CriteriaBuilder|Predicate' -g '*.java'
rg -n 'enum \w+ implements|switch \(.*\)' -g '*.java'
```

**Сильный кейс:** стратегия через `Map<String, Handler>` и цена добавления новой; цепочка фильтров/обработчиков; декоратор вокруг клиента; шаблонный метод с хуками; прокси через AOP; событийная развязка и её цена (потеря при падении, eventually); фабрика с регистрацией; State через enum с переходами; `Specification` для динамических запросов. Антикейсы с последствиями: god service, anemic domain, primitive obsession, feature envy, скрытая связанность через события.

**Пропускай:** `@Service` + `@Repository` без выбора, DTO-классы.

---

## 6. Spring: конфигурация и бины

**Ищи:**
```bash
rg -n '@Configuration|@Bean|@ConditionalOn|@Profile|@Primary|@Qualifier|@Scope|@Lazy|@DependsOn' -g '*.java'
rg -n '@PostConstruct|@PreDestroy|InitializingBean|DisposableBean|BeanPostProcessor|BeanFactoryPostProcessor|ApplicationContextAware' -g '*.java'
rg -n '@ConfigurationProperties|@Value\(' -g '*.java'
rg -n '@Enable[A-Z]\w+|@Import\(' -g '*.java'
rg -n 'ObjectProvider|ApplicationContext|Environment ' -g '*.java'
rg -n 'spring.factories|AutoConfiguration.imports' -g '*.{resources,java,imports,factories}'
```

**Сильный кейс:** порядок инициализации и `@PostConstruct`; prototype-бин в singleton (утечка состояния); `@Lazy` как лекарство от цикла (и почему симптом); `@ConditionalOnProperty`/`@Profile`; валидация `@ConfigurationProperties`; `@Primary` против `@Qualifier`; BeanPostProcessor с прокси; self-invocation и потеря `@Transactional`/`@Async`; `@EventListener` до готовности контекста; порядок через `@Order`; кастомный стартер.

**Пропускай:** обычное объявление `@Bean RestTemplate`.

---

## 7. Авторизация и безопасность

**Ищи:**
```bash
rg -n 'SecurityFilterChain|WebSecurityCustomizer|authorizeHttpRequests|permitAll|hasRole|hasAuthority|anyRequest' -g '*.java'
rg -n '@EnableMethodSecurity|@PreAuthorize|@PostAuthorize|@Secured|@PreFilter|@PostFilter' -g '*.java'
rg -n 'JwtDecoder|JwtEncoder|JwtAuthenticationConverter|oauth2ResourceServer|AuthenticationManager|UserDetailsService' -g '*.java'
rg -n 'PasswordEncoder|BCrypt|Argon2|SecurityContextHolder|AuthenticationEntryPoint|AccessDeniedHandler' -g '*.java'
rg -n 'OncePerRequestFilter|addFilterBefore|addFilterAfter|csrf|cors|sessionManagement' -g '*.java'
rg -n '@AuthenticationPrincipal|GrantedAuthority|SimpleGrantedAuthority' -g '*.java'
```

**Сильный кейс:** маппинг claims → authorities; object-level авторизация (IDOR) и где она проверяется; порядок фильтров и что ломается при перестановке; 401 против 403 и единый контракт; CSRF отключён осознанно; CORS; stateless-сессия; `@PreAuthorize` с бином и SpEL; security на прокси-методах; пароль и делегирующий энкодер; аудит доступа.

**Пропускай:** `permitAll()` на публичном эндпоинте без контекста, `@PreAuthorize("hasRole('USER')")` без объяснения.

---

## 8. HTTP API и клиенты

**Ищи:**
```bash
rg -n '@RestController|@RequestMapping|@GetMapping|@PostMapping|@RequestBody|@PathVariable|@RequestParam' -g '*.java'
rg -n '@Valid|@Validated|@ControllerAdvice|ProblemDetail|@ResponseStatus|ResponseEntity' -g '*.java'
rg -n 'Pageable|Page<|Slice<|Sort\.|@PageableDefault' -g '*.java'
rg -n 'RestTemplate|RestClient|WebClient|FeignClient|@HttpExchange|HttpServiceProxyFactory' -g '*.java'
rg -n 'Retryable|CircuitBreaker|RateLimiter|Bulkhead|TimeLimiter|resilience4j|retryWhen|timeout\(' -g '*.java'
rg -n '@JsonView|@JsonProperty|@JsonIgnore|@JsonInclude|ObjectMapper|@JsonNaming' -g '*.java'
rg -n 'Idempotency|Idempotent|If-Match|ETag|X-Request-Id|api/v[0-9]' -g '*.java'
```

**Сильный кейс:** единый контракт ошибок; границы DTO и сущности; валидация групп; пагинация и белый список сортировок; keyset вместо offset; идемпотентность POST; версионирование API; таймауты и retry клиента согласованы с сервером; `WebClient` и retry/backoff; декодирование ошибок внешнего API; лимиты размера и файлов; async/SSE; кодировка и content negotiation.

**Пропускай:** простой `@GetMapping` возврата списка.

---

## 9. Совместимость и версии

**Ищи:**
```bash
rg -n '<java.version>|maven.compiler|<release>|<source>|<target>|toolchain' pom.xml build.gradle* 2>/dev/null
rg -n '<artifactId>|<version>|dependencyManagement|<parent>|platform\(' pom.xml build.gradle* 2>/dev/null | head -100
rg -n '@Deprecated|SuppressWarnings\("deprecation"\)|javax\.|jakarta\.' -g '*.java'
rg -n 'maven-enforcer|dependencyConvergence|resolutionStrategy|force\(' pom.xml build.gradle* 2>/dev/null
rg -n 'deprecat|migrat|upgrade|TODO.*(version|upgrade)|FIXME' -g '*.java' -g '*.md' -g '*.yml' | head -40
```

**Сильный кейс:** зафиксированная транзитивная версия и причина; BOM и его границы; несовпадение toolchain и компилятора; `javax` → `jakarta` остатки; deprecated API с планом замены; Kotlin/Java interop (`@JvmStatic`, nullability); annotation processor без версии; профили под разные версии; миграционные заметки в коде.

**Пропускай:** список зависимостей без решения.

---

## 10. Логирование, метрики, трейсинг

**Ищи:**
```bash
rg -n 'LoggerFactory|@Slf4j|log\.(trace|debug|info|warn|error)|Logger ' -g '*.java'
rg -n 'MDC\.|putCloseable|traceId|spanId|Baggage|@NewSpan|Tracer|Observation|@Observed' -g '*.java'
rg -n 'MeterRegistry|Counter|Timer|Gauge|DistributionSummary|@Timed|@Counted' -g '*.java'
rg -n 'logback|log4j2|AsyncAppender|JsonEncoder|LogstashEncoder|mask|obfuscat' -g '*.{xml,yml,yaml,java}'
rg -n 'management\.|actuator|HealthIndicator|ApplicationReadyEvent' -g '*.{yml,yaml,properties,java}'
rg -n 'System\.out|printStackTrace|String\.format.*log|log\.(info|debug)\(.*\+' -g '*.java'
```

**Сильный кейс:** MDC и его проброс в async/шедулер; структурированные логи и контракт полей; маскирование чувствительных данных; async appender и потеря логов при падении; уровни по пакетам; логирование исключения с cause и без двойного лога; кастомная метрика с тегами (и кардинальность); HealthIndicator; метрики шедулера; аудит-лог; логирование в цикле.

**Пропускай:** `log.info("start")` без контекста.

---

## 11. Тесты

**Ищи:**
```bash
rg -n '@SpringBootTest|@WebMvcTest|@DataJpaTest|@JsonTest|@Testcontainers|@Container|@DynamicPropertySource' -g '*Test*.java'
rg -n '@MockBean|@MockitoBean|@Mock|@Spy|@InjectMocks|MockMvc|WebTestClient|TestRestTemplate|WireMock' -g '*Test*.java'
rg -n '@ParameterizedTest|@MethodSource|@CsvSource|@ValueSource|@Nested|@DisplayName|@Timeout|Awaitility' -g '*Test*.java'
rg -n '@Sql|@ActiveProfiles|@DirtiesContext|@Transactional|TestEntityManager|@TestConfiguration' -g '*Test*.java'
rg -n 'verify\(|times\(|never\(|ArgumentCaptor|assertAll|assertThatThrownBy' -g '*Test*.java'
```

**Сильный кейс:** тестовый пирамидный выбор (`@WebMvcTest` против `@SpringBootTest` и цена); Testcontainers и переиспользование; `@DynamicPropertySource` под контейнер; WireMock для внешнего API; параметризация граничных случаев; Awaitility для async; `@Transactional` в тесте и семантика flush; `@Sql` и данные; тест-билдеры; `@WithMockUser` и security; починка flaky; тест проверяет поведение, а не моки; контрактный тест.

**Пропускай:** тесты геттеров, маппинга, конфигов, дубли одного сценария.

---

## 12. БД: маппинг, транзакции, запросы, индексы, миграции

**Ищи:**
```bash
rg -n '@Entity|@Table|@OneToMany|@ManyToOne|@ManyToMany|@OneToOne|@JoinColumn|@JoinFetch' -g '*.java'
rg -n '@EntityGraph|@BatchSize|@Fetch\(|FetchType\.(EAGER|LAZY)|@DynamicUpdate|@NaturalId' -g '*.java'
rg -n '@Transactional|propagation =|isolation =|readOnly|rollbackFor' -g '*.java'
rg -n '@Version|@Lock|LockModeType|OptimisticLock|PessimisticLock' -g '*.java'
rg -n '@Query|@Modifying|nativeQuery|EntityManager|createQuery|CriteriaBuilder|Specification' -g '*.java'
rg -n 'JdbcTemplate|NamedParameterJdbcTemplate|batchUpdate|RowMapper|@Mapper|@Select' -g '*.java'
rg -n '@Index|uniqueConstraints|CREATE (UNIQUE )?INDEX|CONCURRENTLY' -g '*.{java,sql,xml}'
rg --files -g '**/db/migration/**' -g '*changelog*' -g '*.sql' | head -50
rg -n 'Pageable|Page<|Slice<|findBy|existsBy|countBy|deleteBy' -g '*Repository*.java'
rg -n 'hikari|maximum-pool-size|connection-timeout|datasource' -g '*.{yml,yaml,properties}'
```

**Сильный кейс:** N+1, найденный и исправленный (`@EntityGraph`, `join fetch`, `@BatchSize`) — показать запросы; `@Transactional` и self-invocation; `REQUIRES_NEW` для аудита; `readOnly` и flush; optimistic lock `@Version` с retry; pessimistic `@Lock`; `@Modifying` без `clearAutomatically`; нативный запрос с проекцией; оконные функции/CTE; keyset-пагинация; fetch join + `Pageable` (предупреждение Hibernate); equals/hashCode и Lombok на сущности; `@Convert` для JSON-колонки; аудит `@CreatedDate`; индекс под конкретный запрос; `CREATE INDEX CONCURRENTLY`; expand-contract миграция; гонка на unique constraint; `existsBy` вместо `findBy`; размер пула и таймауты.

**Пропускай:** `findById`, `save`, простой CRUD-репозиторий.

---

## 13. Кеширование

**Ищи:**
```bash
rg -n '@EnableCaching|@Cacheable|@CacheEvict|@CachePut|CacheManager|CacheManagerCustomizer' -g '*.java'
rg -n 'Caffeine|RedisCache|RedisCacheManager|TTL|expireAfter|maximumSize' -g '*.java'
rg -n 'sync = true|unless =|key =|allEntries|beforeInvocation' -g '*.java'
rg -n 'CacheErrorHandler|TransactionAwareCacheManagerProxy|@CacheEvict.*@Transactional' -g '*.java'
```

**Сильный кейс:** ключ кеша и коллизии; TTL и его источник; `sync=true` против stampede; инвалидация после коммита транзакции; локальный Caffeine против распределённого Redis; сериализация значений; кеширование null; `@CachePut` вместо `@Cacheable`; кеш на уровне репозитория; per-tenant ключи; прогретые кеши и деградация при недоступности.

**Пропускай:** `@Cacheable` на методе, который вызывается один раз.

---

## 14. Kafka и очереди

**Ищи:**
```bash
rg -n '@KafkaListener|KafkaTemplate|ProducerRecord|@KafkaHandler|@SendTo' -g '*.java'
rg -n 'AckMode|enable.auto.commit|Acknowledgment|manual ack|CONTAINER' -g '*.java'
rg -n '@RetryableTopic|DefaultErrorHandler|DeadLetterPublishingRecoverer|SeekToCurrentErrorHandler|@DltHandler|ErrorHandlingDeserializer' -g '*.java'
rg -n 'ConcurrentKafkaListenerContainerFactory|batch|isolation.level|enable.idempotence|transactionIdPrefix' -g '*.java'
rg -n 'KafkaTransactionManager|@Transactional|KafkaTemplate.*send' -g '*.java'
rg -n 'spring\.kafka|bootstrap-servers|group-id|max-poll-records|auto-offset-reset' -g '*.{yml,yaml,properties}'
rg -n 'Outbox|outbox|Inbox|inbox|dedup|idempot' -g '*.{java,sql}'
rg -n '@RabbitListener|RabbitTemplate|DLX|dead-letter' -g '*.java'
```

**Сильный кейс:** обработчик ошибок и DLQ; retry-топик с backoff; ручной ack и батчи; идемпотентный консьюмер (inbox-таблица/дедуп); порядок и ключ партиции; масштабирование консьюмеров и партиции; poison pill; read-process-write транзакция и границы exactly-once; `ErrorHandlingDeserializer`; outbox-публикатор; схема сообщения и её эволюция; лаг и алерты; at-least-once и почему это нормально.

**Пропускай:** `@KafkaListener` с `log.info` и без обработки ошибок, если в проекте это единственное место — тогда это пробел, а не кейс.

---

## 15. Синхронные и асинхронные вызовы

**Ищи:**
```bash
rg -n '@EnableAsync|@Async|TaskExecutor|ThreadPoolTaskExecutor|AsyncConfigurer|AsyncUncaughtExceptionHandler' -g '*.java'
rg -n 'CompletableFuture|orTimeout|completeOnTimeout|allOf|thenCombine|handle\(|exceptionally' -g '*.java'
rg -n 'ApplicationEventPublisher|@EventListener|@Async|publishEvent' -g '*.java'
rg -n 'WebClient|Mono<|Flux<|timeout\(|retryWhen|onErrorResume' -g '*.java'
rg -n 'outbox|saga|compensat|eventual|2PC|XA' -g '*.{java,sql,md}'
```

**Сильный кейс:** пул и политика отказа для `@Async`; проброс контекста (MDC, security, tenant); `@Async` + `@Transactional` (что коммитится раньше); self-invocation; timeout и отмена; композиция `CompletableFuture`; событие до коммита против `@TransactionalEventListener(AFTER_COMMIT)`; дубли и идемпотентность; outbox против 2PC; компенсации и eventual consistency; блокирующий вызов внутри реактивной цепочки.

**Пропускай:** `@Async` на методе без побочных эффектов.

---

## 16. Шедулеры и фоновые задачи

**Ищи:**
```bash
rg -n '@EnableScheduling|@Scheduled|fixedRate|fixedDelay|initialDelay|cron' -g '*.java'
rg -n 'TaskScheduler|ThreadPoolTaskScheduler|scheduling.pool.size' -g '*.{java,yml,yaml,properties}'
rg -n '@SchedulerLock|ShedLock|LockProvider|Quartz|JobDetail|Trigger|@DisallowConcurrentExecution|misfire' -g '*.java'
rg -n 'Redisson|RLock|tryLock|distributed lock|leader' -g '*.java'
rg -n 'CronJob|schedule:' -g '*.{yml,yaml}'
```

**Сильный кейс:** `fixedRate` против `fixedDelay` и наложение запусков; размер пула шедулера (по умолчанию один поток); распределённая блокировка (ShedLock/Redis) и её TTL; идемпотентность повторного запуска; misfire-политика Quartz; обработка ошибок, чтобы задача не умирала; метрики и алерты по задачам; батч-обработка чанками; timezone в cron; ручной запуск и dry-run.

**Пропускай:** `@Scheduled(fixedRate = 1000)` с `log.info`.

---

## 17. Другие хранилища

**Ищи:**
```bash
rg -n 'RedisTemplate|StringRedisTemplate|ReactiveRedisTemplate|@RedisHash|RedisRepository' -g '*.java'
rg -n 'ElasticsearchRepository|ElasticsearchOperations|RestHighLevelClient|@Document|@Field' -g '*.java'
rg -n 'MongoRepository|MongoTemplate|Aggregation|@Document' -g '*.java'
rg -n 'S3Client|S3Presigner|Minio|presigned|multipart' -g '*.java'
rg -n 'CassandraRepository|CqlSession|ClickHouse|Neo4j|JdbcTemplate' -g '*.java'
rg -n '@Primary|@Qualifier.*DataSource|AbstractRoutingDataSource|readOnly.*DataSource|replica' -g '*.java'
```

**Сильный кейс:** сериализация в Redis (JDK против JSON) и совместимость версий значений; TTL и инвалидация; распределённая блокировка/лимитер; маппинг индекса Elastic и рассинхрон со схемой; refresh-политика и видимость; агрегация Mongo; транзакции Mongo и их цена; presigned URL и права; несколько datasource и маршрутизация; реплика для чтения и лаг; S3 multipart и retry.

**Пропускай:** `redisTemplate.opsForValue().set/get` без политики.

---

## Приложение: другие стеки

Если JVM-кода нет — те же категории по аналогичным механизмам, без выдачи за Java.

| Категория | Python | Go | Node |
|---|---|---|---|
| Исключения | `raise`, свои `Exception`, middleware ошибок | `error`, `errors.Is/As`, `%w` | `throw`, `Error.cause`, error middleware |
| Коллекции | `dict`/`set`, `collections`, `functools` | slices, maps, generics | `Map`/`Set`, `lodash` |
| Конкурентность | `asyncio`, `threading`, `multiprocessing`, `GIL` | goroutines, channels, `sync`, `context` | event loop, `worker_threads`, `AbortSignal` |
| Паттерны | protocol/ABC, DI-контейнеры, декораторы | интерфейсы, functional options | NestJS providers, middleware |
| Конфигурация | pydantic Settings, env, DI | viper/env, `wire` | NestJS ConfigModule, DI |
| Авторизация | FastAPI dependencies, JWT middleware | middleware, JWT | guards, Passport |
| HTTP | FastAPI/DRF, httpx | net/http, chi/gin, resty | Express/Nest, axios/fetch |
| Логи/метрики | structlog, prometheus_client, OpenTelemetry | zap/slog, prometheus | pino, prom-client |
| Тесты | pytest, fixtures, testcontainers | testing, testify, testcontainers | Jest/Vitest, supertest |
| БД | SQLAlchemy/Alembic, Django ORM | GORM, sqlc, golang-migrate | Prisma/TypeORM, Knex |
| Кеш | redis-py, cachetools | go-redis, bigcache | ioredis, lru-cache |
| Очереди | Kafka (aiokafka), Celery, dramatiq | sarama, NATS | bullmq, kafkajs |
| Async/шедулеры | asyncio tasks, APScheduler, Celery beat | goroutines, robfig/cron, k8s CronJob | setInterval, node-cron, BullMQ repeatable |
| Другие хранилища | elasticsearch-py, pymongo, boto3 | official clients | official clients |
